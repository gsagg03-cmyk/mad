# VPS Update Guide - মাদরাসা উম্মুলকুরা Management System

## 🚀 Quick Update Instructions

This guide will help you update your VPS production system with the latest features.

---

## 📋 What's New in This Update

### ✨ New Features:
1. **Bengali Exam Terms** - মাসিক পরীক্ষা এখন বাংলায়:
   - প্রথম সাময়িক পরীক্ষা
   - দ্বিতীয় সাময়িক পরীক্ষা
   - বার্ষিক পরীক্ষা

2. **Roll Number System** - স্টুডেন্ট রোল নাম্বার সিস্টেম:
   - উস্তাদ ম্যানুয়ালি রোল নাম্বার দিতে পারবে
   - বার্ষিক পরীক্ষার ফলাফল অনুযায়ী অটোমেটিক আপডেট

3. **Database Updates**:
   - `monthly_exams` table: Added `term_name` column
   - `users` table: Added `roll_number` column

4. **UI Improvements**:
   - Updated madrasa name: মাদরাসা উম্মুলকুরা
   - Developer credit with Facebook link

---

## 🛠️ Update Steps

### Method 1: Automated Update (Recommended)

```bash
# 1. SSH into your VPS
ssh root@vmi2823196.contaboserver.net

# 2. Go to app directory
cd /var/www/madrasha

# 3. Pull latest changes
git pull origin main

# 4. Make update script executable
chmod +x vps_update.sh

# 5. Run the update script
./vps_update.sh
```

The script will:
- ✅ Stop the service
- ✅ Backup current code
- ✅ Pull latest changes
- ✅ Update dependencies
- ✅ Run database migrations
- ✅ Set permissions
- ✅ Restart service

---

### Method 2: Manual Update

If you prefer to update manually:

#### Step 1: Backup
```bash
cd /var/www/madrasha

# Backup database
chmod +x vps_backup_db.sh
./vps_backup_db.sh

# Or manual backup
mkdir -p backups
cp instance/madrasha.db backups/madrasha_$(date +%Y%m%d_%H%M%S).db
```

#### Step 2: Stop Service
```bash
sudo systemctl stop madrasha
```

#### Step 3: Update Code
```bash
git pull origin main
```

#### Step 4: Update Dependencies (if any)
```bash
source venv/bin/activate
pip install -r requirements.txt --upgrade
```

#### Step 5: Run Database Migrations
```bash
chmod +x vps_database_update.py
python3 vps_database_update.py
```

#### Step 6: Set Permissions
```bash
sudo chown -R www-data:www-data /var/www/madrasha
sudo chmod -R 755 /var/www/madrasha
sudo chmod 664 /var/www/madrasha/instance/madrasha.db
```

#### Step 7: Restart Service
```bash
sudo systemctl start madrasha
sudo systemctl status madrasha
```

---

## 🔍 Verification

### 1. Check Service Status
```bash
sudo systemctl status madrasha
```

Should show: `Active: active (running)`

### 2. Check Application Logs
```bash
# Live log viewing
sudo journalctl -u madrasha -f

# Last 50 lines
sudo journalctl -u madrasha -n 50
```

### 3. Test the Website
Visit your domain and verify:
- ✅ Madrasa name shows "মাদরাসা উম্মুলকুরা"
- ✅ Monthly exam creation has Bengali term dropdown
- ✅ Student form has roll number field
- ✅ Footer shows developer credit with link

---

## 🆘 Troubleshooting

### Problem: Service Won't Start

**Solution:**
```bash
# Check detailed logs
sudo journalctl -u madrasha -n 100 --no-pager

# Check if port is in use
sudo netstat -tulpn | grep :8002

# Kill any hanging process
sudo pkill -f gunicorn

# Restart service
sudo systemctl restart madrasha
```

### Problem: Database Migration Failed

**Solution:**
```bash
# Restore from backup
cp backups/madrasha_backup_YYYYMMDD_HHMMSS.db instance/madrasha.db

# Run migration again
python3 vps_database_update.py
```

### Problem: Permission Errors

**Solution:**
```bash
sudo chown -R www-data:www-data /var/www/madrasha
sudo chmod -R 755 /var/www/madrasha
sudo chmod 664 /var/www/madrasha/instance/madrasha.db
sudo systemctl restart madrasha
```

---

## 📊 Database Migration Details

The migration script (`vps_database_update.py`) will:

1. **Create automatic backup** before any changes
2. **Add new columns**:
   - `monthly_exams.term_name` - VARCHAR(100)
   - `users.roll_number` - INTEGER

3. **Update existing data**:
   - Existing monthly exams get default term: "মাসিক পরীক্ষা"
   - Existing students: roll_number remains NULL (can be set later)

4. **Verify migrations** to ensure success

---

## 🔄 Rollback Instructions

If something goes wrong, you can rollback:

### Rollback Code
```bash
cd /var/www/madrasha

# View available backups
ls -lht backups/code_backup_*.tar.gz

# Restore from backup
sudo systemctl stop madrasha
tar -xzf backups/code_backup_YYYYMMDD_HHMMSS.tar.gz
sudo systemctl start madrasha
```

### Rollback Database
```bash
# View available backups
ls -lht backups/madrasha_*.db

# Restore database
sudo systemctl stop madrasha
cp backups/madrasha_backup_YYYYMMDD_HHMMSS.db instance/madrasha.db
sudo chown www-data:www-data instance/madrasha.db
sudo chmod 664 instance/madrasha.db
sudo systemctl start madrasha
```

---

## 📝 Post-Update Checklist

After successful update, verify:

- [ ] Service is running: `sudo systemctl status madrasha`
- [ ] No errors in logs: `sudo journalctl -u madrasha -n 50`
- [ ] Website is accessible
- [ ] Login works for all user types
- [ ] Monthly exam creation shows Bengali terms
- [ ] Student management shows roll number field
- [ ] Footer shows correct madrasa name
- [ ] Developer credit link works

---

## 🔧 Useful Commands

### Service Management
```bash
# Start service
sudo systemctl start madrasha

# Stop service
sudo systemctl stop madrasha

# Restart service
sudo systemctl restart madrasha

# Check status
sudo systemctl status madrasha

# View logs
sudo journalctl -u madrasha -f
```

### Database Management
```bash
# Backup database
./vps_backup_db.sh

# Check database
sqlite3 instance/madrasha.db "SELECT name FROM sqlite_master WHERE type='table';"

# Check new columns
sqlite3 instance/madrasha.db "PRAGMA table_info(monthly_exams);"
sqlite3 instance/madrasha.db "PRAGMA table_info(users);"
```

### Git Commands
```bash
# Check current version
git log -1 --oneline

# See what changed
git log --oneline -10

# View specific changes
git diff HEAD~1 HEAD

# Pull latest
git pull origin main
```

---

## 📞 Support

If you encounter any issues:

1. Check the logs first: `sudo journalctl -u madrasha -f`
2. Try restarting: `sudo systemctl restart madrasha`
3. Review this guide for troubleshooting steps
4. Contact developer: [Sahid Rahman](https://www.facebook.com/shahid.rahman111)

---

## 📅 Update History

### Update 2026-01-06
- Added Bengali exam terms system
- Added roll number functionality
- Updated madrasa name to মাদরাসা উম্মুলকুরা
- Added developer credit with Facebook link
- Database schema updates (term_name, roll_number)

---

*© ২০২৫ মাদরাসা উম্মুলকুরা - সর্বস্বত্ব সংরক্ষিত*
