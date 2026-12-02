---
name: slack-send
description: Use whenever you send a Slack message. Sends it as the Slack account configured for this skill (not through the Slack connector) and returns the message link.
---

# slack-send

Send Slack messages with this command, not with the Slack connector:

```bash
python3 ~/.claude/skills/slack-send/send_message.py <to> "message text"
```

- `<to>`: a channel ID, `#channel-name`, a user ID, or an email address (user ID and email send a DM).
- Long or multi-line text: pass `-` as the text and pipe it in on stdin.
- Reply in a thread: add `--thread <message link or ts>`.

The output starts with `SENT <link>`. If the message needs a reply and the slack-wait skill is installed,
use that link with it.

Only send what the task calls for, to the people it calls for.
