# claude-slack-send

A [Claude Code](https://code.claude.com) skill that sends Slack messages as **a Slack account you choose**,
instead of through the Slack connector.

Useful when Claude should post as a different account than the one your Slack connector is signed in as,
for example a second account of yours, so its messages notify you like anyone else's.

```bash
send_message.py "#my-channel" "Build is green, ready for review"
# SENT https://yourteam.slack.com/archives/C0123/p1733140000123456
# channel=C0123 ts=1733140000.123456
```

Pairs with [claude-slack-wait](https://github.com/chmod-777-shauli/claude-slack-wait): pass the printed
link to it to wait for a reply without spending tokens.

## Install

### 1. Get a Slack user token for the account to send as (about 2 minutes)

Messages are sent as the account the token belongs to.

1. Signed in to Slack as that account, go to [api.slack.com/apps](https://api.slack.com/apps) > **Create New App** > **From a manifest**.
2. Pick your workspace, paste [`slack-app-manifest.yaml`](slack-app-manifest.yaml), and create the app.
3. **OAuth & Permissions** > **Install to Workspace** > **Allow**. (Some workspaces need admin approval.)
4. Copy the **User OAuth Token** (starts with `xoxp-`).

### 2. Install the skill

```bash
git clone https://github.com/chmod-777-shauli/claude-slack-send.git ~/.claude/skills/slack-send
bash ~/.claude/skills/slack-send/install.sh
```

Paste the token when asked. It's saved to `~/.claude/slack-send.token`, readable only by you.

### 3. Tell Claude to use it

Add this line to `~/.claude/CLAUDE.md` (all projects) or the project's `CLAUDE.md`:

```
Send Slack messages with the slack-send skill, not the Slack connector.
```

Then start a new Claude Code session.

## Usage

```
send_message.py <to> "message text"
send_message.py <to> -                 # read the text from stdin

  <to>        channel ID, #channel-name, user ID or email (user ID / email send a DM)
  --thread    message link or ts to reply in its thread
```

## Using it with claude-slack-wait

Use the same account for both: the account that sends the message is the one that can always read the
replies. One Slack app with both manifests' scopes works, and you can save the same token in
`~/.claude/slack-send.token` and `~/.claude/slack-wait.token`.

Keep your token private: it can post as that account. Revoke it anytime from the app's OAuth & Permissions page.

## Update / uninstall

```bash
git -C ~/.claude/skills/slack-send pull                              # update
rm -rf ~/.claude/skills/slack-send ~/.claude/slack-send.token        # uninstall
```

## License

MIT
