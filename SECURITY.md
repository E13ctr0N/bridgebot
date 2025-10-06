# Security Guidelines

## 🔒 Security Measures Implemented

### 1. **Secret Management**
- ✅ All secrets stored in `.env` file
- ✅ `.env` file excluded from version control
- ✅ No hardcoded tokens or credentials
- ✅ Validation of token format

### 2. **Data Protection**
- ✅ Only bridge hashes stored, never actual bridge IPs
- ✅ SQLite database uses parameterized queries (SQL injection protection)
- ✅ Sensitive data not logged in plain text
- ✅ Automatic cleanup of old data

### 3. **Input Validation**
- ✅ Bridge format validation
- ✅ IP address and port validation
- ✅ HTML tag sanitization
- ✅ Bot token validation

### 4. **Network Security**
- ✅ HTTP timeouts configured
- ✅ Proper error handling for network requests
- ✅ Rate limiting implemented
- ✅ User-Agent headers set

## ⚠️ Security Considerations

### **Database Location**
- Database is stored in `~/.tor-bridge-bot/bridges.db` by default
- Ensure proper file permissions: `chmod 600 ~/.tor-bridge-bot/bridges.db`
- Consider using encrypted storage for sensitive environments

### **Logging**
- Debug logs may contain sensitive information
- Set `DEBUG=0` in production
- Monitor log files for sensitive data leakage
- Rotate logs regularly

### **Environment Variables**
- Never commit `.env` file to version control
- Use strong, unique tokens
- Rotate tokens regularly
- Monitor for token exposure

### **File Permissions**
```bash
# Set proper permissions
chmod 600 .env
chmod 600 ~/.tor-bridge-bot/bridges.db
chmod 755 src/main.py
```

## 🛡️ Additional Security Recommendations

### **For Production Deployment:**

1. **Use a dedicated user:**
   ```bash
   sudo useradd -r -s /bin/false tor-bridge-bot
   sudo chown -R tor-bridge-bot:tor-bridge-bot /home/tor-bridge-bot
   ```

2. **Set up log rotation:**
   ```bash
   # /etc/logrotate.d/tor-bridge-bot
   /home/tor-bridge-bot/logs/*.log {
       daily
       rotate 7
       compress
       delaycompress
       missingok
       notifempty
       create 644 tor-bridge-bot tor-bridge-bot
   }
   ```

3. **Monitor for anomalies:**
   - Monitor log files for errors
   - Set up alerts for failed bot connections
   - Monitor database size and growth

4. **Regular security updates:**
   - Keep Python dependencies updated
   - Monitor for security advisories
   - Regular security audits

## 🚨 Incident Response

### **If Token is Compromised:**
1. Immediately revoke token at @BotFather
2. Generate new token
3. Update `.env` file
4. Restart service
5. Review logs for unauthorized access

### **If Database is Compromised:**
1. Stop the service
2. Backup current database
3. Review access logs
4. Consider data migration if needed
5. Restart with new database if necessary

## 📞 Security Contact

For security issues, please:
1. Do not create public issues
2. Contact maintainer privately
3. Provide detailed information about the vulnerability
4. Allow reasonable time for response

---

**Remember: Security is an ongoing process, not a one-time setup!**
