#!/usr/bin/env python3
"""
Simple PostgreSQL setup for Marketing Analytics
"""

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import os
import argparse
import sys

def create_database():
    """Create database and table"""
    # Database config - modify as needed
    import getpass
    DB_CONFIG = {
        'host': 'localhost',
        'user': getpass.getuser(),  # Use current macOS user
        'port': 5432
    }
    
    print("Creating database...")
    
    # Connect to default database to create our database
    DB_CONFIG['database'] = getpass.getuser()  # Connect to user's default database first
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = True
    cursor = conn.cursor()
    
    try:
        cursor.execute("CREATE DATABASE marketing_analytics")
        print("✅ Database created")
    except psycopg2.errors.DuplicateDatabase:
        print("ℹ️  Database already exists")
    
    cursor.close()
    conn.close()
    
    # Connect to our database
    DB_CONFIG['database'] = 'marketing_analytics'
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # Create table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS marketing_data (
            id SERIAL PRIMARY KEY,
            week DATE,
            channel VARCHAR(50),
            platform VARCHAR(50),
            country VARCHAR(50),
            cost DECIMAL(12,2),
            impressions BIGINT,
            clicks INTEGER,
            sales DECIMAL(12,2),
            is_promotional BOOLEAN,
            promotion_type VARCHAR(100),
            is_adv INTEGER
        )
    """)
    
    # Create indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_week ON marketing_data(week)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_platform ON marketing_data(platform)")
    
    conn.commit()
    cursor.close()
    conn.close()
    print("✅ Table and indexes created")

def load_data():
    """Load CSV data into PostgreSQL"""
    print("Loading data...")
    
    # Find CSV file
    csv_path = '../modelling/models/SRD_FINAL.csv'
    if not os.path.exists(csv_path):
        csv_path = 'modelling/models/SRD_FINAL.csv'
    
    df = pd.read_csv(csv_path)
    df['week'] = pd.to_datetime(df['week'], format='%d-%m-%Y')
    
    # Handle boolean conversion more carefully
    df['is_promotional'] = df['is_promotional'].astype(str).map({'TRUE': True, 'FALSE': False, 'nan': False}).fillna(False)
    
    # Fill missing values
    df['promotion_type'] = df['promotion_type'].fillna('Regular')
    df = df.dropna(subset=['week', 'cost', 'impressions', 'clicks', 'sales'])
    
    print(f"Loaded {len(df)} rows from CSV")
    
    # Connect and insert
    import getpass
    conn = psycopg2.connect(
        host='localhost',
        database='marketing_analytics',
        user=getpass.getuser(),
        port=5432
    )
    cursor = conn.cursor()
    
    # Clear existing data
    cursor.execute("DELETE FROM marketing_data")
    
    # Prepare data
    data = [
        (
            row['week'].date(), row['channel'], row['platform'], row['country'],
            float(row['cost']), int(row['impressions']), int(row['clicks']),
            float(row['sales']), row['is_promotional'], row['promotion_type'], int(row['is_adv'])
        )
        for _, row in df.iterrows()
    ]
    
    # Bulk insert
    execute_values(
        cursor,
        "INSERT INTO marketing_data (week, channel, platform, country, cost, impressions, clicks, sales, is_promotional, promotion_type, is_adv) VALUES %s",
        data,
        page_size=1000
    )
    
    conn.commit()
    cursor.close()
    conn.close()
    
    print(f"✅ Loaded {len(data)} rows into PostgreSQL")

def main():
    """Main setup function with argument parsing"""
    parser = argparse.ArgumentParser(description='Set up PostgreSQL database for Marketing Analytics')
    parser.add_argument('--reset', action='store_true', help='Reset and recreate the database')
    args = parser.parse_args()
    
    try:
        if args.reset:
            print("🔄 Resetting database...")
            # Drop and recreate database
            import getpass
            DB_CONFIG = {
                'host': 'localhost',
                'user': getpass.getuser(),
                'port': 5432,
                'database': getpass.getuser()
            }
            conn = psycopg2.connect(**DB_CONFIG)
            conn.autocommit = True
            cursor = conn.cursor()
            
            # Drop existing database
            try:
                cursor.execute("DROP DATABASE IF EXISTS marketing_analytics")
                print("🗑️  Dropped existing database")
            except Exception as e:
                print(f"⚠️  Could not drop database: {e}")
            
            cursor.close()
            conn.close()
        
        create_database()
        load_data()
        print("\n🎉 Setup complete!")
        print("Database is ready for use with the Marketing Analytics Dashboard")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure PostgreSQL is running and credentials are correct")

if __name__ == "__main__":
    main()