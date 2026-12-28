"""Reads what Telegram and the session of inbox-daemon.sh answered, and keeps the items that wait for a review (#218, #225).

The session writes its answer after reading messages of a Telegram group, so nothing of it is used before it was checked:
only the fields below are written, and an answer that breaks a rule is refused as a whole. The number of the last message
comes from Telegram, never from the session.

  inbox-answer.py check PENDING_FILE OFFSET_FILE     fails when the result of a check could not be kept in these files
  inbox-answer.py messages < updates                 the number of the group, that of the bot and the answer of getUpdates, each
                                                     with a NUL behind it, because other accounts can list the arguments (#245):
                                                     prints the last update_id (or an empty line), and on the next line the
                                                     messages of the group, as a JSON list
  inbox-answer.py use PENDING_FILE LAST < answer     adds the items of the answer to the file; prints the status and the
                                                     number of items that wait
On failure: the reason on standard error, exit status 1, and no file changed.
"""
import json
import os
import stat
import sys
import tempfile

# Ask macOS whether a file can be deleted or replaced, and whether files can be taken out of a folder: _DELETE_OK and _RMFILE_OK of
# <sys/unistd.h>. A file can be locked, and a folder can allow new files only.
DELETE, TAKE_OUT = (1 << 12, 1 << 14) if sys.platform == 'darwin' else (os.F_OK, os.F_OK)
STATUSES = ('no_actionable_messages', 'pending_review')


def fail_unless(condition, reason):
    if not condition:
        sys.exit(reason)


def is_text(value):
    return isinstance(value, str) and value.strip() != ''


def is_number(value, low):
    return type(value) is int and low <= value < 10 ** 18       # inbox-daemon.sh reads at most 18 digits


def waiting(path):
    """The items that already wait. An older version wrote them without a check, so only the list itself is checked."""
    try:
        with open(path, 'rb') as file:
            content = file.read()
        items = json.loads(content)['items'] if content.strip() else []
    except FileNotFoundError:
        return []
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as error:
        sys.exit(f'{path} 讀不出來（{type(error).__name__}），裡面可能有還沒審核的項目。請修好或移走這個檔案')
    fail_unless(isinstance(items, list), f'{path} 讀不出來（items 不是清單），裡面可能有還沒審核的項目。請修好或移走這個檔案')
    return items


def check(pending, offset):
    """Says before anybody is asked that a result could not be written: the same messages would come again each time."""
    for setting, name in (('pending_file', pending), ('offset_file', offset)):
        # As the system reads the path, one link after the other: realpath drops a slash at the end and a `..` behind a
        # folder that does not exist, and says nothing about a link that leads back to itself.
        path = name
        for _ in range(32):                             # macOS follows no more
            if os.path.islink(path):
                path = os.path.join(os.path.dirname(path), os.readlink(path))
        folder = os.path.dirname(path) or '.'
        fits = (os.path.basename(path) not in ('', '.', '..')
                and os.path.isdir(folder) and os.access(folder, os.W_OK | os.X_OK)
                and (setting == 'offset_file' or os.access(folder, TAKE_OUT)))      # `write` puts a new file in place of the old one
        try:
            if not stat.S_ISREG(os.lstat(path).st_mode):
                fits = False
            elif setting == 'offset_file':
                fits = os.access(path, os.W_OK)
            else:
                fits = fits and os.access(path, DELETE)
        except FileNotFoundError:
            pass
        except OSError:                                     # such as a name that is too long
            fits = False
        fail_unless(fits, f'{setting}（{name}）不是可以寫入的檔案，或它的資料夾不存在、不能寫入')
    waiting(pending)


def messages(group, bot, text):
    try:
        answer = json.loads(text)
    except (ValueError, RecursionError):
        sys.exit('Telegram 的回覆不是 JSON')
    fail_unless(isinstance(answer, dict) and answer.get('ok') is True and isinstance(answer.get('result'), list),
                f'Telegram 沒有給訊息：{answer.get("description") if isinstance(answer, dict) else ""}')
    last, found = None, []
    for update in answer['result']:
        fail_unless(isinstance(update, dict) and is_number(update.get('update_id'), 0), 'Telegram 的回覆有不能用的 update_id')
        last = max(update['update_id'], last or 0)
        message = update.get('message') or update.get('edited_message') or {}
        sender, text = message.get('from', {}), message.get('text') or message.get('caption')
        if str(message.get('chat', {}).get('id')) == group and str(sender.get('id')) != bot and text:
            replied = message.get('reply_to_message', {})
            found.append({'message_id': message.get('message_id'), 'user_id': sender.get('id'),
                          'name': ' '.join(filter(None, (sender.get('first_name'), sender.get('last_name')))), 'text': text,
                          'reply_to': replied.get('text') or replied.get('caption')})
    # Claude Code puts the content of a file into a request that holds `@` and its path, without any tool. In JSON `\u0040`
    # is the same character. The list is in UTF-8, which has no half of a pair of surrogates. It stays on one line for every
    # reader, so that no message can pass for a setting (#245).
    found = json.dumps(found, ensure_ascii=False)
    for character in '@\x7f\x85\u2028\u2029':
        found = found.replace(character, f'\\u{ord(character):04x}')
    sys.stdout.buffer.write(f"{'' if last is None else last}\n{found}\n".encode('utf-8', 'replace'))


def last_object(text):
    """The last JSON object with a status, whatever text is around it and on however many lines it is."""
    decoder, found, at = json.JSONDecoder(), None, text.find('{')
    while at >= 0:
        try:
            value, end = decoder.raw_decode(text, at)
            found = value if 'status' in value else found
        except (ValueError, RecursionError):
            end = at + 1
        at = text.find('{', end)
    fail_unless(found, '回覆不能用：找不到有 status 的 JSON')
    return found


def checked(item, number):
    where = f'回覆不能用：第 {number} 項的'
    fail_unless(isinstance(item, dict), f'{where}內容不是物件')
    kind, issue = item.get('type'), item.get('issue_number')
    fail_unless(kind in ('new_issue', 'update_issue'), f'{where} type 不對')
    fail_unless(is_number(issue, 1) if kind == 'update_issue' else issue is None, f'{where} issue_number 不對')
    fail_unless(is_text(item.get('title')) and len(f"{item['title']}.".splitlines()) == 1, f'{where} title 不對')
    fail_unless(is_text(item.get('body')), f'{where} body 不對')
    for key in ('labels', 'source_messages'):
        value = item.get(key)
        fail_unless(value is None or isinstance(value, list) and all(isinstance(text, str) for text in value), f'{where} {key} 不對')
    fail_unless(item.get('consensus') is None or isinstance(item['consensus'], str), f'{where} consensus 不對')
    known = ('type', 'issue_number', 'title', 'body', 'labels', 'source_messages', 'consensus')
    return {key: item[key] for key in known if item.get(key) is not None}


def write(path, value):
    """Puts a new file, for its owner only, in place of the old one, so that nobody reads half of it."""
    path = os.path.realpath(path)
    handle, new = tempfile.mkstemp(dir=os.path.dirname(path), prefix='.bot-inbox-')
    try:
        with os.fdopen(handle, 'wb') as file:
            file.write((json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8', 'replace'))
        os.replace(new, path)
    except BaseException:
        os.unlink(new)
        raise


def use(path, last, text):
    answer = last_object(text)
    status, items = answer['status'], answer.get('items')
    fail_unless(isinstance(status, str) and status in STATUSES, '回覆不能用：status 不對')
    kept = waiting(path)
    if status == 'pending_review':
        fail_unless(isinstance(items, list) and items, '回覆不能用：items 不是清單，或是空的')
        kept = kept + [checked(item, number) for number, item in enumerate(items, 1)]
        write(path, {'status': status, 'last_update_id': last, 'items': kept})
    print(status, len(kept), sep='\n')


if __name__ == '__main__':
    command, *names = sys.argv[1:]
    if command == 'check':
        check(*names)
    else:
        given = sys.stdin.buffer.read().decode('utf-8', 'replace')
        messages(*given.split('\0')[:3]) if command == 'messages' else use(names[0], int(names[1]), given)
