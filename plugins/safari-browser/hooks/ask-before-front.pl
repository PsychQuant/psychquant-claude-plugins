#!/usr/bin/perl
# Ask the person before a command brings Safari to the front (#246).
#
# safari-browser works behind what the person is doing. Three flags change that: --foreground, --native and --allow-hid.
# An agent can add them on its own, so this PreToolUse hook answers "ask" for a call that has one, and says nothing for
# every other call. Where nobody can answer, Claude Code does not run the call and gives the agent the reason.
#
# hooks.json has a condition for the Bash tool, but Claude Code runs a hook without it for a command that it cannot take
# apart, and with a condition like */safari-browser for each command with a $VARIABLE. So this script reads the command
# itself, as words of a shell. It is a question and no boundary: a flag in a script that the command runs is not seen.
#
# Perl, because macOS has it. /usr/bin/python3 opens an installer window on a Mac without the developer tools.
use strict;
use warnings;

# Which subcommand has which flag. Only these texts go into the answer, and nothing of the command.
my %flags = (upload => ['native', 'allow-hid'], pdf => ['allow-hid'], open => ['foreground', 'allow-hid'], tab => ['foreground']);
my %does = (
    'foreground' => 'raises the window of the page and brings Safari to the front',
    'native'     => 'opens a file dialog, with Safari in front, and uses the keyboard',
    'allow-hid'  => 'brings Safari to the front and uses the keyboard',
);
my (%asked, %variable);

my $input = do { local $/; <STDIN> // '' };
exit 0 unless $input =~ /foreground|native|allow-hid/;    # most commands end here, before the module is loaded
require JSON::PP;
my $event = eval { JSON::PP->new->utf8(0)->decode($input) };
exit 0 unless ref $event eq 'HASH' && ref $event->{tool_input} eq 'HASH';
my $tool = $event->{tool_name} // '';

if ($tool =~ /^mcp__.*__safari[._](upload|pdf|open|tab)(?:[._](?:switch|new))?$/) {
    my ($subcommand, $options) = ($1, $event->{tool_input}{options});
    exit 0 unless ref $options eq 'HASH';
    judge($subcommand, map { "--$_" } grep { JSON::PP::is_bool($options->{$_}) && $options->{$_} } keys %$options);
} elsif ($tool eq 'Bash') {
    my $command = $event->{tool_input}{command};
    exit 0 if !defined $command || ref $command || $command !~ /--(?:foreground|native|allow-hid)/;
    utf8::encode($command);    # bytes: in a long text with other letters, finding a place is slow
    $command =~ s/\\\n//g;
    commands(\$command, '');
}
exit 0 unless %asked;

my $what = join ' ', map { my $s = $_; map { "`safari-browser $s --$_` $does{$_}." } grep { $asked{$s}{$_} } @{ $flags{$s} } } sort keys %asked;
print JSON::PP->new->canonical->encode({ hookSpecificOutput => {
    hookEventName => 'PreToolUse', permissionDecision => 'ask',
    permissionDecisionReason => "This takes the screen from the person: $what Allow it only when you are not typing. "
        . 'Claude: when this was not allowed, do it without the flag, or say why it is needed and wait.',
} }), "\n";

# The flags among the arguments of one call that this subcommand has.
sub judge {
    my ($subcommand, @arguments) = @_;
    my %given = map { $_ => 1 } @arguments;
    $given{"--$_"} and $asked{$subcommand}{$_} = 1 for @{ $flags{$subcommand} };
}

# One command, as words. What a shell allows before the name of a program is left out first.
sub command {
    my @words = map { /^\$\{?(\w+)(?:\[[\@*]\])?\}?$/ && $variable{$1} ? @{ $variable{$1} } : $_ } @_;
    while (@words && $words[0] =~ /^(\w+)\+?=(.*)$/s) { $variable{$1} = [split ' ', $2]; shift @words }
    while (@words && $words[0] =~ /^(?:\w+=.*|if|then|elif|else|while|until|do|!|\{|time|nohup|command|builtin|exec|env|nice|stdbuf|noglob|timeout|xargs)$/s) {
        shift @words;
        shift @words while @words && $words[0] =~ /^(?:-.*|\d+(?:\.\d+)?[smhd]?)$/;
    }
    return unless @words && shift(@words) =~ m{(?:^|/)safari-browser$};
    while (@words && $words[0] =~ /^-/) {
        # `--pacing cauchy` and its like are the options that have a place in front of the subcommand.
        my $option = shift @words;
        shift @words if $option =~ /^--pacing[\w-]*$/;
    }
    return unless @words && $flags{ $words[0] };
    my $subcommand = shift @words;
    my @arguments;
    for (@words) { last if $_ eq '--'; push @arguments, $_ }
    judge($subcommand, @arguments);
}

# Reads commands up to $end, which is ')' in $(...), '`' between backticks and '' for the whole text. The words of an
# array, NAME=( ... ), are kept: `F=(--native)` and "${F[@]}" are one way to write the flag.
sub commands {
    my ($text, $end) = @_;
    my ($word, @words, @heredocs, $skip);
    my $finish = sub { if (defined $word) { $skip ? undef $skip : push @words, $word; undef $word } };
    my $run = sub { $finish->(); undef $skip; command(@words) if @words; @words = () };
    while (($$text =~ /\G(?=.)/gcs)) {
        if ($$text =~ /\G([^\s'"\\\$`#;&|()<>]+)/gc) { $word .= $1 }
        elsif ($$text =~ /\G[ \t\r]+/gc) { $finish->() }
        elsif ($$text =~ /\G\n/gc) {
            $run->();
            for my $heredoc (splice @heredocs) { $$text =~ /\G.*?^\t*\Q$heredoc\E$/gcms or pos($$text) = length $$text }
        }
        elsif (!defined $word && $$text =~ /\G#[^\n]*/gc) { }
        elsif ($$text =~ /\G#/gc) { $word .= '#' }
        elsif ($$text =~ /\G\\(.)/gcs) { $word .= $1 }
        elsif ($$text =~ /\G'([^']*)(?:'|\z)/gc) { $word .= $1 }
        elsif ($$text =~ /\G\$'((?:[^'\\]|\\.)*+)(?:'|\z)/gcs) { $word .= $1 }
        elsif ($$text =~ /\G"/gc) { $word .= quoted($text) }
        elsif ($$text =~ /\G(\$\{[^}]*\}?|\$\w+)/gc) { $word .= $1 }
        elsif ($$text =~ /\G\$\(/gc) { commands($text, ')'); $word .= '$' }
        elsif ($end eq '`' && $$text =~ /\G`/gc) { $run->(); return }
        elsif ($$text =~ /\G`/gc) { commands($text, '`'); $word .= '$' }
        elsif ($$text =~ /\G<<<|\G[<>]\(/gc) { $finish->(); $$text =~ /\G(?<=\()/gc ? commands($text, ')') : ($skip = 1) }
        elsif ($$text =~ /\G<<-?[ \t]*(['"\\]?)([\w.-]+)\1?/gc) { $finish->(); push @heredocs, $2 }
        elsif ($$text =~ /\G(?:&>>?|[<>]+[&|]?)/gc) {
            # The number of a redirection belongs to it, and so does the word after it.
            undef $word if defined $word && $word =~ /^\d+$/;
            $finish->(); $skip = 1;
        }
        elsif (defined $word && !@words && $word =~ /^\w+\+?=$/ && $$text =~ /\G\(/gc) {
            my ($name) = $word =~ /^(\w+)/;
            undef $word;
            $variable{$name} = array($text);
        }
        elsif ($$text =~ /\G\(/gc) { $run->(); commands($text, ')') }
        elsif ($$text =~ /\G\)/gc) { $run->(); return if $end eq ')' }
        elsif ($$text =~ /\G[;&|]/gc) { $run->() }
        else { $$text =~ /\G(.)/gcs; $word .= $1 }
    }
    $run->();
}

# The words of an array, up to its parenthesis.
sub array {
    my ($text) = @_;
    my ($word, @words);
    while ($$text =~ /\G(?=.)/gcs) {
        if ($$text =~ /\G([^\s'"\\)]+)/gc) { $word .= $1 }
        elsif ($$text =~ /\G\s+/gc) { push @words, $word if defined $word; undef $word }
        elsif ($$text =~ /\G\\(.)/gcs) { $word .= $1 }
        elsif ($$text =~ /\G'([^']*)(?:'|\z)/gc) { $word .= $1 }
        elsif ($$text =~ /\G"/gc) { $word .= quoted($text) }
        elsif ($$text =~ /\G\)/gc) { last }
        else { $$text =~ /\G./gcs }
    }
    push @words, $word if defined $word;
    return \@words;
}

# The text up to the closing double quote. The commands in it run, so they are read as well.
sub quoted {
    my ($text) = @_;
    my $value = '';
    while ($$text =~ /\G(?=.)/gcs) {
        if ($$text =~ /\G([^"\\\$`]+)/gc) { $value .= $1 }
        elsif ($$text =~ /\G"/gc) { last }
        elsif ($$text =~ /\G\\(.)/gcs) { $value .= $1 }
        elsif ($$text =~ /\G\$\((?!\()/gc) { commands($text, ')'); $value .= '$' }
        elsif ($$text =~ /\G`/gc) { commands($text, '`'); $value .= '$' }
        else { $$text =~ /\G(.)/gcs; $value .= $1 }
    }
    return $value;
}
