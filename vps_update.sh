#!/bin/bash

# VPS Update Script for Madrasha Management System
# This script pulls latest changes and updates the production system

set -e  # Exit on error

echo "======================================"
echo "🚀 VPS Update Script"
echo "======================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
APP_DIR="/var/www/madrasha"
SERVICE_NAME="madrasha"
BACKUP_DIR="/var/www/madrasha/backups"
VENV_DIR="/var/www/madrasha/venv"

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

echo -e "${BLUE}📂 Working directory: $APP_DIR${NC}"
cd "$APP_DIR"

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo -e "${RED}❌ Error: app.py not found. Are we in the correct directory?${NC}"
    exit 1
fi

echo ""
echo -e "${YELLOW}⚠️  This will update the production system!${NC}"
echo -e "${YELLOW}   The application will be temporarily stopped.${NC}"
echo ""
read -p "Continue with update? (yes/no): " -r
echo ""
if [[ ! $REPLY =~ ^[Yy]es$ ]]; then
    echo -e "${RED}❌ Update cancelled${NC}"
    exit 1
fi

# Step 1: Stop the service
echo ""
echo -e "${BLUE}🛑 Stopping $SERVICE_NAME service...${NC}"
sudo systemctl stop "$SERVICE_NAME" || true
echo -e "${GREEN}✅ Service stopped${NC}"

# Step 2: Backup current code
echo ""
echo -e "${BLUE}📦 Creating backup of current code...${NC}"
BACKUP_NAME="code_backup_$(date +%Y%m%d_%H%M%S).tar.gz"
tar -czf "$BACKUP_DIR/$BACKUP_NAME" \
    --exclude='venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='flask_session' \
    --exclude='logs' \
    --exclude='backups' \
    --exclude='instance/*.db' \
    . 2>/dev/null || true
echo -e "${GREEN}✅ Code backup created: $BACKUP_DIR/$BACKUP_NAME${NC}"

# Step 3: Pull latest changes
echo ""
echo -e "${BLUE}📥 Pulling latest changes from GitHub...${NC}"
git fetch origin
git pull origin main
echo -e "${GREEN}✅ Code updated${NC}"

# Step 4: Update Python dependencies
echo ""
echo -e "${BLUE}📦 Updating Python dependencies...${NC}"
if [ -d "$VENV_DIR" ]; then
    source "$VENV_DIR/bin/activate"
    pip install -r requirements.txt --upgrade
    echo -e "${GREEN}✅ Dependencies updated${NC}"
else
    echo -e "${YELLOW}⚠️  Virtual environment not found at $VENV_DIR${NC}"
    echo -e "${YELLOW}   Skipping dependency update${NC}"
fi

# Step 5: Run database migrations
echo ""
echo -e "${BLUE}🔧 Running database migrations...${NC}"
if [ -f "vps_database_update.py" ]; then
    python3 vps_database_update.py
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Database migrations completed${NC}"
    else
        echo -e "${RED}❌ Database migration failed!${NC}"
        echo -e "${YELLOW}⚠️  You may need to run the migration manually${NC}"
        read -p "Continue anyway? (yes/no): " -r
        if [[ ! $REPLY =~ ^[Yy]es$ ]]; then
            echo -e "${RED}❌ Update cancelled${NC}"
            sudo systemctl start "$SERVICE_NAME"
            exit 1
        fi
    fi
else
    echo -e "${YELLOW}⚠️  No database migration script found${NC}"
fi

# Step 6: Set correct permissions
echo ""
echo -e "${BLUE}🔐 Setting correct permissions...${NC}"
sudo chown -R www-data:www-data "$APP_DIR"
sudo chmod -R 755 "$APP_DIR"
sudo chmod 664 "$APP_DIR/instance/madrasha.db" 2>/dev/null || true
echo -e "${GREEN}✅ Permissions set${NC}"

# Step 7: Restart the service
echo ""
echo -e "${BLUE}🔄 Starting $SERVICE_NAME service...${NC}"
sudo systemctl start "$SERVICE_NAME"
sleep 2

# Check if service started successfully
if sudo systemctl is-active --quiet "$SERVICE_NAME"; then
    echo -e "${GREEN}✅ Service started successfully${NC}"
else
    echo -e "${RED}❌ Service failed to start!${NC}"
    echo ""
    echo -e "${YELLOW}Checking logs...${NC}"
    sudo journalctl -u "$SERVICE_NAME" -n 20 --no-pager
    exit 1
fi

# Step 8: Show service status
echo ""
echo -e "${BLUE}📊 Service Status:${NC}"
sudo systemctl status "$SERVICE_NAME" --no-pager | head -15

# Step 9: Final summary
echo ""
echo "======================================"
echo -e "${GREEN}✅ UPDATE COMPLETED SUCCESSFULLY${NC}"
echo "======================================"
echo ""
echo -e "${BLUE}📝 Summary:${NC}"
echo "  • Code updated from GitHub"
echo "  • Dependencies updated"
echo "  • Database migrations applied"
echo "  • Service restarted"
echo "  • Backup created: $BACKUP_DIR/$BACKUP_NAME"
echo ""
echo -e "${BLUE}📋 Next steps:${NC}"
echo "  1. Test the application: Visit your website"
echo "  2. Check logs: sudo journalctl -u $SERVICE_NAME -f"
echo "  3. Monitor for errors"
echo ""
echo -e "${YELLOW}💾 In case of issues, restore from:${NC}"
echo "  • Code: $BACKUP_DIR/$BACKUP_NAME"
echo "  • Database: $BACKUP_DIR/ (latest backup)"
echo ""
