from app import app, db
from sqlalchemy import text

with app.app_context():
    # Define the list of new columns to add to the WorkOrder table
    new_columns = [
        ("wo_received_date", "DATE"),
        ("work_released", "BOOLEAN DEFAULT 0"),
        ("estimate_needed", "BOOLEAN DEFAULT 0"),
        ("estimate_amount", "FLOAT"),
        ("estimate_submitted_date", "DATE"),
        ("estimate_approved", "BOOLEAN DEFAULT 0"),
        ("pur_received_date", "DATE"),
        ("pur_number", "VARCHAR(50)"),
        ("report_needed", "BOOLEAN DEFAULT 0"),
        ("report_review_by_beverly", "VARCHAR(50)"),
        ("report_review_needed", "BOOLEAN DEFAULT 0"),
        ("report_approved_date", "DATE"),
        ("completion_notice_email_date", "DATE"),
        ("ready_to_bill", "BOOLEAN DEFAULT 0"),
        ("check_for_ot", "BOOLEAN DEFAULT 0"),
        ("time_adjustments", "TEXT"),
        ("change_order_date", "DATE"),
        ("co_submitted_date", "DATE"),
        ("co_approval_received_date", "DATE"),
        ("notes", "TEXT"),
    ]

    # Try adding each new column, skip if it already exists
    for col_name, col_type in new_columns:
        try:
            db.session.execute(text(f"ALTER TABLE work_order ADD COLUMN {col_name} {col_type}"))
            print(f"✓ Added column {col_name}")
        except Exception as e:
            if "duplicate column name" in str(e).lower() or "already exists" in str(e).lower():
                print(f"↺ Column {col_name} already exists, skipping.")
            else:
                print(f"⚠️ Error adding {col_name}: {e}")

    # Commit all schema updates
    db.session.commit()
    print("\n✓ WorkOrder table updated successfully!")

    # Create any missing tables (safe to call — doesn’t overwrite data)
    db.create_all()
    print("✓ Verified all tables exist.")
