#!/bin/bash

# Emergency Database Backup Script
# Creates a timestamped backup of the madrasha database

set -e

# Configuration
DB_PATH="/var/www/madrasha/instance/madrasha.db"
BACKUP_DIR="/var/www/madrasha/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/madrasha_backup_$TIMESTAMP.db"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}======================================"
echo "📦 Database Backup Script"
echo "======================================${NC}"
echo ""

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

# Check if database exists
if [ ! -f "$DB_PATH" ]; then
    echo -e "${RED}❌ Error: Database not found at $DB_PATH${NC}"
    exit 1
fi

# Create backup
echo -e "${BLUE}Creating backup...${NC}"
cp "$DB_PATH" "$BACKUP_FILE"

# Verify backup
if [ -f "$BACKUP_FILE" ]; then
    ORIGINAL_SIZE=$(stat -c%s "$DB_PATH")
    BACKUP_SIZE=$(stat -c%s "$BACKUP_FILE")
    
    echo -e "${GREEN}✅ Backup created successfully${NC}"
    echo ""
    echo "📊 Backup Details:"
    echo "  • Location: $BACKUP_FILE"
    echo "  • Size: $(numfmt --to=iec-i --suffix=B $BACKUP_SIZE)"
    echo "  • Timestamp: $TIMESTAMP"
    echo ""
    
    # List recent backups
    echo -e "${BLUE}📂 Recent Backups:${NC}"
    ls -lht "$BACKUP_DIR"/*.db 2>/dev/null | head -5 || echo "  No previous backups found"
    echo ""
    
    # Cleanup old backups (keep last 10)
    echo -e "${BLUE}🧹 Cleaning up old backups (keeping last 10)...${NC}"
    cd "$BACKUP_DIR"
    ls -t madrasha_backup_*.db 2>/dev/null | tail -n +11 | xargs -r rm
    echo -e "${GREEN}✅ Cleanup completed${NC}"
    echo ""
    
    echo -e "${GREEN}======================================"
    echo "✅ Backup Complete"
    echo "======================================${NC}"
else
    echo -e "${RED}❌ Backup failed!${NC}"
    exit 1
fi
