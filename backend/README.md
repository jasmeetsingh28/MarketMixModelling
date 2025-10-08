# PostgreSQL Setup for Marketing Analytics

## Quick Setup

### 1. Install PostgreSQL
```bash
# macOS
brew install postgresql
brew services start postgresql

# Ubuntu
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

### 2. Configure Database
```bash
# Set postgres password (use 'password' for simplicity or change in setup_db.py)
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'password';"
```

### 3. Setup Database and Load Data
```bash
cd backend
python setup_db.py
```

### 4. Update Database Credentials
Edit `db_processor.py` line 21 to match your PostgreSQL password:
```python
'password': 'your_actual_password',
```

### 5. Start the Server
```bash
python server.py
```

## Benefits of PostgreSQL

✅ **10-100x faster** than CSV loading  
✅ **Memory efficient** - no need to load entire dataset  
✅ **Scalable** - handles larger datasets easily  
✅ **Reliable** - ACID compliance and data integrity  
✅ **Production ready** - proper database for deployment  

## Troubleshooting

**Connection refused?**
- Check PostgreSQL is running: `brew services list | grep postgresql`
- Verify password in `db_processor.py`

**Database doesn't exist?**
- Run `python setup_db.py` again

**Permission denied?**
- Make sure PostgreSQL user has correct permissions