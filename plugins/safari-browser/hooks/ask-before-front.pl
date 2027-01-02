#!/usr/bin/perl
# Ask the person before a command brings Safari to the front (#246).
#
# safari-browser works behind what the person is doing. Three flags change that: --foreground, --native and --allow-hid.
# An agent can add them on its own, so this PreToolUse hook answers "ask" for a call that has one, and says nothing for
# every other call. Where nobody can answer, Claude Code does not run the call and gives the agent the reason.
#
# hooks.json has no condition such as `Bash(safari-browser *)`: with one, Claude Code 2.1.358 did not call the hook for
# `timeout 60 safari-browser ...`, `find -exec` and `bash -c`, and called it for commands without the program. So the hook
# looks at each Bash command, and leaves at once when none of the flags is in it. It is a question and no boundary: a flag
# in a script that the command runs is not seen.
#
# Perl, because macOS has it. /usr/bin/python3 opens an installer window on a Mac without the developer tools.
use strict;
use warnings;

# Which subcommand has which flag. Only these texts go into the answer, and nothing of the command.
my %flags = (upload => ['native', 'allow-hid'], pdf => ['allow-hid'], open => ['foreground', 'allow-hid'], tab => ['foreground']);
my %does = (
    'foreground' => 'raises the window of the page and brings Safari to the front, so that it gets what you type',
    'native'     => 'opens a file dialog, with Safari in front; do not type or copy anything until it is done',
    'allow-hid'  => 'brings Safari to the front; do not type or copy anything until it is done',
);
# Programs and words that run the command after them.
my $launcher = qr/^(?:.*\/)?(?:sudo|doas|env|nice|nohup|time|stdbuf|g?timeout|xargs|command|builtin|exec|noglob|caffeinate|arch|setsid)$/;
# What can stand in front of a command or of an assignment.
my $reserved = qr/^(?:if|then|elif|else|while|until|do|!|\{|export|declare|typeset|local|readonly)$/;
my $shell = qr{(?:^|/)(?:ba|z|da)?sh$};
my $flag = qr/^--(?:foreground|native|allow-hid)$/;
# %whole: flags that are a value of their own somewhere, F=--native or F=(--native). %part: flags that a value has among
# other words. @open: calls with an argument that a variable gives, as [subcommand, are there quotes around all of them].
my (%asked, %whole, %part, @open, $named);

# An error of this script must not stop the person's work: Claude Code takes exit code 2 as "do not run it".
eval { look(do { local $/; <STDIN> // '' }); 1 };
exit 0 unless %asked;

my $what = join ' ', map { my $s = $_; map { "`safari-browser $s --$_` $does{$_}." } grep { $asked{$s}{$_} } @{ $flags{$s} } } sort keys %asked;
print JSON::PP->new->canonical->encode({ hookSpecificOutput => {
    hookEventName => 'PreToolUse', permissionDecision => 'ask',
    permissionDecisionReason => "This takes the screen from the person: $what Allow it only when you are not typing. "
        . 'Claude: when this was not allowed, do it without the flag, or say why it is needed and wait.',
} }), "\n";

sub look {
    my ($input) = @_;
    return unless $input =~ /foreground|native|allow-hid/;    # most commands end here, before the module is loaded
    require JSON::PP;
    my $event = JSON::PP->new->utf8(0)->decode($input);
    return unless ref $event eq 'HASH' && ref $event->{tool_input} eq 'HASH';
    my $tool = $event->{tool_name} // '';
    if ($tool =~ /^mcp__.*__safari[._](?:(upload|pdf|open)|(tab)[._](?:switch|new|focus))$/) {
        my ($subcommand, $options) = ($1 // $2, $event->{tool_input}{options});
        return unless ref $options eq 'HASH';
        judge($subcommand, map { "--$_" } grep { JSON::PP::is_bool($options->{$_}) && $options->{$_} } keys %$options);
    } elsif ($tool eq 'Bash') {
        my $command = $event->{tool_input}{command};
        return if !defined $command || ref $command || $command !~ /--(?:foreground|native|allow-hid)/;
        utf8::encode($command);    # bytes: in a long text with other letters, finding a place is slow
        commands(\$command, '');
        # What a variable has at last depends on what runs. So a flag that some value has counts for each call that takes
        # an argument from a variable. In double quotes a value stays one word, and only a value of its own is the flag.
        for (@open) { my ($subcommand, $quoted) = @$_; judge($subcommand, keys %whole, $quoted ? () : keys %part) }
    }
}

# The flags among the arguments of one call that this subcommand has.
sub judge {
    my ($subcommand, @arguments) = @_;
    my %given = map { $_ => 1 } @arguments;
    $given{"--$_"} and $asked{$subcommand}{$_} = 1 for @{ $flags{$subcommand} };
}

# A value that a variable, an array or a script gets.
sub value {
    for (@_) {
        my $value = s/^\x01//r =~ s/^\[[^\]]*\]\+?=//r;    # ([0]=--native)
        $whole{$value} = 1 if $value =~ $flag;
        $part{$_} = 1 for grep { $_ =~ $flag } split ' ', $value;
        next unless $value =~ m{(?:^|[/\s])safari-browser(?:\s|$)};
        $named = 1;    # SB=~/bin/safari-browser
        script($value) if $value =~ /\s/;    # C="safari-browser upload --native"
    }
}

# The words without what stands in front of the command, and without the marks.
sub plain {
    my @words = map { s/^\x01//r } @_;
    shift @words while @words && ($words[0] =~ $reserved || $words[0] =~ /^\w+\+?=/);
    return @words;
}

# A text that a shell runs.
sub script {
    my ($text) = @_;
    $text =~ s/^\x01//;
    $text =~ tr/\x02/$/;
    commands(\$text, '');
}

# One command, as words. A \x01 in front of a word says that it was in double quotes, and \x02 is a $ from single quotes.
sub command {
    my @words = @_;
    while (@words) {
        if ($words[0] =~ $reserved) {
            shift @words;
            shift @words while @words && $words[0] =~ /^-/;
        }
        elsif ($words[0] =~ /^\w+(?:\[[^\]]*\])?\+?=(.*)$/s) { value($1); shift @words }
        else { last }
    }
    return unless @words;
    # SB=$(command -v safari-browser): what this prints can be the program of a later call, or of the one around it.
    $named = 1 if $words[0] =~ m{(?:^|/)(?:command|type|whence|which)$} && grep { m{(?:^\x01?|/)safari-browser$} } @words;
    if ($words[0] =~ /^(?:for|set|select)$/) { return value(@words) }
    if ($words[0] =~ m{(?:^|/)find$}) {
        # find ... -exec one command \; -exec another {} +
        my @command;
        while (defined(my $word = shift @words)) {
            next unless $word =~ /^\x01?-(?:exec|ok)(?:dir)?$/;
            @command = ();
            push @command, shift @words while @words && $words[0] !~ /^\x01?[;+]$/;
            command(@command);
        }
        return;
    }
    if ($words[0] =~ $launcher) {
        shift @words while @words && $words[0] !~ m{(?:^\x01?|/)(?:safari-browser|(?:ba|z|da)?sh|eval|echo|printf)$}
            && !($named && $words[0] =~ /\$/ && @words > 1 && $words[1] =~ /^\x01?(?:-|upload$|pdf$|open$|tab$)/);
    }
    my $program = (shift @words // return) =~ s/^\x01//r;
    if ($program eq 'eval') { return script(join ' ', grep { $_ ne '--' } map { s/^\x01//r } @words) }
    if ($program =~ $shell) {
        my $has_text;
        while (@words && $words[0] =~ /^[-+]/) {
            my $option = shift @words;
            $has_text = 1 if $option =~ /^-\w*c/;
            shift @words if $option =~ /^[-+]\w*[oO]$/;    # -o pipefail
        }
        return unless $has_text && @words;
        my $text = shift @words;
        value(@words);    # "$1" and "$@" of that text
        return script($text);
    }
    return unless $program =~ m{(?:^|/)safari-browser$} || $program =~ /\$/ && $named;
    while (@words && $words[0] =~ /^\x01?-/) {
        # `--pacing cauchy` and its like are the options that have a place in front of the subcommand.
        shift @words if shift(@words) =~ /^\x01?--pacing[\w-]*$/;
    }
    my $subcommand = (shift @words // return) =~ s/^\x01//r;
    return unless $flags{$subcommand};
    # These two have no flag. The word counts only in its place: `tab 2 --profile unmark --foreground` goes to a tab.
    return if $subcommand eq 'tab' && ($words[0] // '') =~ /^\x01?(?:is-marked|unmark)$/;
    my @arguments;
    for (@words) { last if /^\x01?--$/; push @arguments, $_ }
    judge($subcommand, map { s/^\x01//r } @arguments);
    my @given = grep { /^\x01?\$/ } @arguments;
    push @open, [$subcommand, !grep { !/^\x01/ } @given] if @given;
}

# Reads commands up to $end, which is ')' in $(...), '`' between backticks and '' for the whole text.
sub commands {
    my ($text, $end) = @_;
    my ($word, @words, @heredocs, $skip);
    my $case = 0;
    # $skip: the next word is the file of a redirection.
    my $finish = sub { if (defined $word) { $skip ? undef $skip : push @words, $word; undef $word } };
    my $run = sub {
        $finish->();
        undef $skip;
        return unless @words;
        my ($first, undef, $third) = plain(@words);
        $case++ if ($first // '') eq 'case' && ($third // '') eq 'in';
        $case-- if $case && ($first // '') eq 'esac';
        command(@words);
        @words = ();
    };
    while ($$text =~ /\G(?=.)/gcs) {
        if ($$text =~ /\G\n/gc) {
            $run->();
            for (splice @heredocs) {
                my ($name, $literal, $script) = @$_;
                my $from = pos $$text;
                my $body = $$text =~ /\G(.*?)^\t*\Q$name\E$/gcms ? $1 : substr $$text, $from;
                pos($$text) = length $$text if pos($$text) == $from;
                # `bash <<EOF` runs the text. In another one a shell runs $(...) and `...` when its name has no quotes.
                if ($script) { commands(\$body, '') } elsif (!$literal) { quoted(\$body, 1) }
            }
        }
        elsif (!defined $word && $$text =~ /\G#[^\n]*/gc) { }
        elsif ($$text =~ /\G[ \t\r]+/gc) { $finish->() }
        elsif ($end eq '`' && $$text =~ /\G`/gc) { $run->(); return }
        elsif ($$text =~ /\G[<>]\(/gc) { undef $skip; commands($text, ')') }
        # One \G in front of the whole pattern: with one in each branch, Perl looks through the rest of the text at every word.
        elsif ($$text =~ /\G(?:<<<|<<-?[ \t]*(?:(['"])(.*?)\1|(\\?)([\w.-]+)))/gc) {
            $finish->();
            my ($name, $literal) = defined $2 ? ($2, 1) : ($4, $3);
            my $program = (plain(@words))[0] // '';
            my $script = $program =~ m{$shell|$launcher|(?:^|/)ssh$} && grep { $_ =~ $shell } @words;
            if (defined $name) { push @heredocs, [$name, $literal, $script] } else { $skip = 1 }
        }
        elsif ($$text =~ /\G(?:&>>?|[<>]+[&|]?)/gc) {
            undef $word if defined $word && $word =~ /^\d+$/;    # the number of a redirection belongs to it
            $finish->();
            $skip = 1;
        }
        elsif (defined $word && $word =~ /^\w+\+?=$/ && $$text =~ /\G\(/gc) { undef $word; array($text) }
        elsif ($$text =~ /\G\(/gc) { $run->(); commands($text, ')') }
        elsif ($$text =~ /\G\)/gc) { $run->(); return if $end eq ')' && !$case }    # not the one of `case x in *.pdf)`
        elsif ($$text =~ /\G[;&|]/gc) { $run->() }
        else { piece($text, \$word) }
    }
    $run->();
}

# The values of an array, up to its parenthesis.
sub array {
    my ($text) = @_;
    my $word;
    while ($$text =~ /\G(?=.)/gcs) {
        if ($$text =~ /\G\s+/gc) { value($word) if defined $word; undef $word }
        elsif (!defined $word && $$text =~ /\G#[^\n]*/gc) { }
        elsif ($$text =~ /\G\)/gc) { last }
        else { piece($text, \$word) }
    }
    value($word) if defined $word;
}

# The next piece of a word.
sub piece {
    my ($text, $word) = @_;
    if ($$text =~ /\G\\\n/gc) { }
    elsif ($$text =~ /\G([^\s'"\\\$`#;&|()<>]+)/gc) { $$word .= $1 }
    elsif ($$text =~ /\G\\(.)/gcs) { $$word .= $1 }
    elsif ($$text =~ /\G'([^']*)(?:'|\z)/gc) { $$word .= $1 =~ tr/$/\x02/r }
    elsif ($$text =~ /\G\$'((?:[^'\\]|\\.)*+)(?:'|\z)/gcs) { $$word .= $1 }
    elsif ($$text =~ /\G"/gc) { my $whole = !defined $$word; my $value = quoted($text); $$word .= ($whole ? "\x01" : '') . $value }
    elsif ($$text =~ /\G\$\{/gc) { braces($text); $$word .= '$' }
    elsif ($$text =~ /\G\$\(/gc) { commands($text, ')'); $$word .= '$' }
    elsif ($$text =~ /\G`/gc) { commands($text, '`'); $$word .= '$' }
    else { $$text =~ /\G(.)/gcs; $$word .= $1 }
}

# ${...}, which can have commands and quotes in it.
sub braces {
    my ($text) = @_;
    while ($$text =~ /\G(?=.)/gcs) {
        my $word;
        if ($$text =~ /\G\}/gc) { return }
        elsif ($$text =~ /\G([^}'"\\\$`]+)/gc) { $word = $1 =~ s/^[\w\[\]@*]*:?[-=+]//r }    # ${NAME:-value}
        else { piece($text, \$word) }
        value($word) if defined $word;
    }
}

# The text up to the closing double quote, or to its end. The commands in it run, so they are read as well.
sub quoted {
    my ($text, $to_the_end) = @_;
    my $value = '';
    while ($$text =~ /\G(?=.)/gcs) {
        if ($$text =~ /\G([^"\\\$`]+)/gc) { $value .= $1 }
        elsif (!$to_the_end && $$text =~ /\G"/gc) { last }
        elsif ($$text =~ /\G\\\n/gc) { }
        elsif ($$text =~ /\G\\(.)/gcs) { $value .= $1 }
        elsif ($$text =~ /\G\$\{/gc) { braces($text); $value .= '$' }
        elsif ($$text =~ /\G\$\((?!\()/gc) { commands($text, ')'); $value .= '$' }
        elsif ($$text =~ /\G`/gc) { commands($text, '`'); $value .= '$' }
        else { $$text =~ /\G(.)/gcs; $value .= $1 }
    }
    return $value;
}
