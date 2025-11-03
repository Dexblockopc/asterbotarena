# 🔒 Security & API Keys Management

## ⚠️ IMPORTANT: Never Commit API Keys

This project uses sensitive API keys that must **NEVER** be committed to Git.

---

## 🔑 API Keys Used

### AsterDEX API
- **API Key**: For trading operations
- **Secret Key**: For signing requests
- **Location**: `config.env` (not committed)

### Telegram Bot (Optional)
- **Bot Token**: For sending notifications
- **Chat ID**: Your Telegram chat for alerts
- **Location**: `config.env` (not committed)

---

## 📁 File Structure

### ✅ Safe Files (Committed to Git)
- `config.env.example` - Template with placeholder values
- `config.py` - Loads config from environment
- `.gitignore` - Ensures sensitive files are ignored

### 🔒 Sensitive Files (NOT Committed)
- `config.env` - Contains real API keys
- `*.key` - Any key files
- `*.secret` - Any secret files

---

## 🛡️ Security Best Practices

### 1. Setup API Keys
```bash
# Copy the example file
cp config.env.example config.env

# Edit with your real keys
nano config.env  # or use any text editor

# Verify .gitignore includes config.env
grep "config.env" .gitignore
```

### 2. Never Share Keys
- ❌ Don't paste keys in chat/email
- ❌ Don't commit keys to Git
- ❌ Don't screenshot keys
- ✅ Use environment variables
- ✅ Use .env files (in .gitignore)
- ✅ Rotate keys if exposed

### 3. Check Before Committing
```bash
# Before git add, check for sensitive data
git diff

# Search for API keys in staged files
git grep -i "api_key" $(git diff --cached --name-only)

# If you accidentally staged config.env
git reset HEAD config.env
```

### 4. If Keys Are Exposed
If you accidentally commit API keys:

```bash
# 1. Immediately revoke the keys on AsterDEX
# 2. Generate new keys
# 3. Update config.env with new keys
# 4. Remove from git history
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch config.env" \
  --prune-empty --tag-name-filter cat -- --all

# 5. Force push (be careful!)
git push origin --force --all
```

---

## 📧 Contact Information

### Public Contact
- **Email**: DEXBLOCK@PROTONMAIL.COM

### Telegram Notifications
The bot can send notifications to your Telegram:
- Trade executions
- P&L updates
- Error alerts
- Performance summaries

**Setup:**
1. Create a bot with [@BotFather](https://t.me/botfather)
2. Get your bot token (format: `123456:ABC-DEF...`)
3. Get your chat ID (use [@userinfobot](https://t.me/userinfobot))
4. Add to `config.env`:
   ```
   TELEGRAM_BOT_TOKEN=your_token_here
   TELEGRAM_CHAT_ID=your_chat_id_here
   ```

---

## 🔍 Verifying Security

### Check .gitignore
```bash
# Ensure config.env is ignored
cat .gitignore | grep config.env
# Should output: config.env
```

### Test Git Ignore
```bash
# Try to add config.env
git add config.env
# Should output: "The following paths are ignored by one of your .gitignore files"
```

### Scan for Exposed Secrets
```bash
# Search for potential secrets in committed files
git log -p | grep -i "api_key\|secret\|password\|token"

# Use git-secrets (optional tool)
git secrets --scan
```

---

## 🌐 Environment Variables (Alternative)

Instead of `config.env`, you can use system environment variables:

```bash
# Linux/Mac
export ASTERDEX_API_KEY="your_key"
export ASTERDEX_SECRET_KEY="your_secret"
export TELEGRAM_BOT_TOKEN="your_token"

# Windows PowerShell
$env:ASTERDEX_API_KEY="your_key"
$env:ASTERDEX_SECRET_KEY="your_secret"
$env:TELEGRAM_BOT_TOKEN="your_token"

# Then run the bot
python run_opportunity_hunter.py
```

---

## 🚨 Security Incident Response

If API keys are compromised:

1. **Immediate Actions**
   - [ ] Revoke compromised keys on AsterDEX
   - [ ] Close all open positions
   - [ ] Change Telegram bot token
   - [ ] Generate new API keys

2. **Investigation**
   - [ ] Check trade history for unauthorized trades
   - [ ] Review account balance changes
   - [ ] Check API access logs on AsterDEX

3. **Prevention**
   - [ ] Update all security practices
   - [ ] Review .gitignore configuration
   - [ ] Implement additional security layers
   - [ ] Enable 2FA on all accounts

4. **Notification**
   - [ ] Report incident to AsterDEX support
   - [ ] Document what happened
   - [ ] Update security documentation

---

## 📖 Additional Resources

- [AsterDEX API Security](https://docs.asterdex.com/security)
- [Git Secrets Tool](https://github.com/awslabs/git-secrets)
- [12 Factor App Config](https://12factor.net/config)
- [OWASP Secrets Management](https://owasp.org/www-community/vulnerabilities/Use_of_hard-coded_password)

---

## ✅ Security Checklist

Before submitting to competition:
- [ ] No API keys in code files
- [ ] config.env is in .gitignore
- [ ] config.env.example has placeholder values only
- [ ] No secrets in git history
- [ ] .env files are ignored
- [ ] README mentions security best practices
- [ ] Contact email is public, not keys

---

**Remember: Security is not optional. Protect your keys!** 🔒

If you discover a security vulnerability in this project, please email: **DEXBLOCK@PROTONMAIL.COM**

