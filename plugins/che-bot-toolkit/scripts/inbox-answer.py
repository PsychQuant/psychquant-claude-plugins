"""Checks what the session of inbox-daemon.sh answered, and keeps the items that wait for a review (#218).

The answer is written after reading messages of a Telegram group, so nothing of it is used before it was checked: only the
fields below are written, and an answer that breaks a rule is refused as a whole.

  inbox-answer.py check PENDING_FILE          fails when items in that file could not be kept
  inbox-answer.py use PENDING_FILE < answer   adds the items of the answer to the file; prints the status, the last
                                              update_id (or an empty line) and the number of items that wait
On failure: the reason on standard error, exit status 1, and no file changed.
"""
import json
import os
import sys
import tempfile

STATUSES = ('no_new_messages', 'no_actionable_messages', 'pending_review')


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


def use(path, text):
    answer = last_object(text)
    status, last, items = answer['status'], answer.get('last_update_id'), answer.get('items')
    fail_unless(isinstance(status, str) and status in STATUSES, '回覆不能用：status 不對')
    fail_unless(is_number(last, 0) or last is None and status == 'no_new_messages', '回覆不能用：last_update_id 不對')
    kept = waiting(path)
    if status == 'pending_review':
        fail_unless(isinstance(items, list) and items, '回覆不能用：items 不是清單，或是空的')
        kept = kept + [checked(item, number) for number, item in enumerate(items, 1)]
        write(path, {'status': status, 'last_update_id': last, 'items': kept})
    print(status, '' if last is None else last, len(kept), sep='\n')


if __name__ == '__main__':
    if sys.argv[1] == 'check':
        waiting(sys.argv[2])
    else:
        use(sys.argv[2], sys.stdin.buffer.read().decode('utf-8', 'replace'))
