"""
============================================================
CROP YIELD & FARMER DATA SYSTEM
Complete Python + SQLite Implementation
For Data Science Students
============================================================
"""

import sqlite3
import os

DB_PATH = "crop_yield.db"
SQL_FILE = "schema.sql"


# ─────────────────────────────────────────
# STEP 1: Database Setup
# ─────────────────────────────────────────

def setup_database():
    """Create database and populate with sample data."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print("🗑️  Old database removed.")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    with open(SQL_FILE, "r") as f:
        raw = f.read()

    # Remove comment lines, then run entire script
    lines = [l for l in raw.split("\n") if not l.strip().startswith("--")]
    sql = "\n".join(lines)
    cursor.executescript(sql)
    conn.commit()
    
    tables = conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
    records = conn.execute("SELECT COUNT(*) FROM Farmer").fetchone()[0]
    print(f"✅ Database created! {tables} tables, {records} farmers loaded.")
    return conn


# ─────────────────────────────────────────
# STEP 2: CRUD Operations
# ─────────────────────────────────────────

def add_farmer(conn, name, age, gender, phone, district_id, land_acres, education):
    """INSERT: Add a new farmer."""
    sql = """INSERT INTO Farmer (farmer_name, age, gender, phone, district_id, land_acres, education)
             VALUES (?, ?, ?, ?, ?, ?, ?)"""
    conn.execute(sql, (name, age, gender, phone, district_id, land_acres, education))
    conn.commit()
    print(f"✅ Farmer '{name}' added successfully!")


def add_crop_yield(conn, farm_id, crop_id, weather_id, year, area, production, fertilizer, pesticide, cost, revenue):
    """INSERT: Record a crop yield."""
    yield_per_acre = round(production / area, 2) if area > 0 else 0
    profit = revenue - cost
    sql = """INSERT INTO CropYield 
             (farm_id, crop_id, weather_id, year, area_sown_acres, production_quintals,
              yield_per_acre, fertilizer_used_kg, pesticide_used_lt,
              cost_of_cultivation, revenue_earned, profit_loss)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
    conn.execute(sql, (farm_id, crop_id, weather_id, year, area, production,
                       yield_per_acre, fertilizer, pesticide, cost, revenue, profit))
    conn.commit()
    print(f"✅ Crop yield record added! Profit/Loss: ₹{profit:,.0f}")


def get_all_farmers(conn):
    """SELECT: Get all farmers with their district and state."""
    sql = """
        SELECT fr.farmer_id, fr.farmer_name, fr.age, fr.gender,
               fr.land_acres, d.district_name, s.state_name, fr.education
        FROM Farmer fr
        JOIN District d ON fr.district_id = d.district_id
        JOIN State s ON d.state_id = s.state_id
        ORDER BY fr.farmer_id
    """
    rows = conn.execute(sql).fetchall()
    print("\n📋 ALL FARMERS")
    print("=" * 90)
    print(f"{'ID':<4} {'Name':<20} {'Age':<5} {'Gender':<8} {'Land(ac)':<10} {'District':<15} {'State':<18} {'Edu'}")
    print("-" * 90)
    for r in rows:
        print(f"{r[0]:<4} {r[1]:<20} {r[2]:<5} {r[3]:<8} {r[4]:<10} {r[5]:<15} {r[6]:<18} {r[7]}")
    print(f"\nTotal Farmers: {len(rows)}")


def update_farmer_land(conn, farmer_id, new_land):
    """UPDATE: Update farmer's land area."""
    conn.execute("UPDATE Farmer SET land_acres = ? WHERE farmer_id = ?", (new_land, farmer_id))
    conn.commit()
    print(f"✅ Farmer ID {farmer_id} land updated to {new_land} acres.")


def delete_farmer(conn, farmer_id):
    """DELETE: Remove a farmer record."""
    conn.execute("DELETE FROM Farmer WHERE farmer_id = ?", (farmer_id,))
    conn.commit()
    print(f"✅ Farmer ID {farmer_id} deleted.")


# ─────────────────────────────────────────
# STEP 3: Analysis Queries
# ─────────────────────────────────────────

def query_most_profitable_crops(conn):
    """Find which crops give best profit on average."""
    sql = """
        SELECT c.crop_name, c.season, c.crop_type,
               ROUND(AVG(cy.yield_per_acre), 2) AS avg_yield,
               ROUND(AVG(cy.profit_loss), 0) AS avg_profit,
               COUNT(*) AS times_grown
        FROM CropYield cy
        JOIN Crop c ON cy.crop_id = c.crop_id
        GROUP BY c.crop_name
        ORDER BY avg_profit DESC
    """
    rows = conn.execute(sql).fetchall()
    print("\n🌾 MOST PROFITABLE CROPS")
    print("=" * 80)
    print(f"{'Crop':<15} {'Season':<8} {'Type':<12} {'Avg Yield':<12} {'Avg Profit(₹)':<18} {'Records'}")
    print("-" * 80)
    for r in rows:
        print(f"{r[0]:<15} {r[1]:<8} {r[2]:<12} {str(r[3])+'qt/ac':<12} {r[4]:>15,.0f}  {r[5]}")


def query_drought_impact(conn):
    """Analyze how drought affects yield and profit."""
    sql = """
        SELECT 
            CASE w.drought WHEN 1 THEN 'Drought Year' ELSE 'Normal Year' END AS condition,
            ROUND(AVG(cy.yield_per_acre), 2) AS avg_yield,
            ROUND(AVG(cy.profit_loss), 0) AS avg_profit,
            COUNT(*) AS records
        FROM CropYield cy
        JOIN Weather w ON cy.weather_id = w.weather_id
        GROUP BY w.drought
    """
    rows = conn.execute(sql).fetchall()
    print("\n🌦️  DROUGHT IMPACT ANALYSIS")
    print("=" * 60)
    print(f"{'Condition':<18} {'Avg Yield(qt/ac)':<20} {'Avg Profit(₹)':<18} {'Records'}")
    print("-" * 60)
    for r in rows:
        print(f"{r[0]:<18} {r[1]:<20} {r[2]:>15,.0f}  {r[3]}")


def query_irrigation_vs_yield(conn):
    """Compare irrigation methods with crop yield."""
    sql = """
        SELECT f.irrigation,
               ROUND(AVG(cy.yield_per_acre), 2) AS avg_yield,
               ROUND(AVG(cy.profit_loss), 0) AS avg_profit,
               COUNT(*) AS farms
        FROM CropYield cy
        JOIN Farm f ON cy.farm_id = f.farm_id
        GROUP BY f.irrigation
        ORDER BY avg_yield DESC
    """
    rows = conn.execute(sql).fetchall()
    print("\n💧 IRRIGATION METHOD vs YIELD")
    print("=" * 60)
    print(f"{'Irrigation':<15} {'Avg Yield(qt/ac)':<20} {'Avg Profit(₹)':<18} {'Farms'}")
    print("-" * 60)
    for r in rows:
        print(f"{r[0]:<15} {r[1]:<20} {r[2]:>15,.0f}  {r[3]}")


def query_top_farmers(conn):
    """Find top 5 most profitable farmers."""
    sql = """
        SELECT fr.farmer_name, d.district_name, s.state_name,
               fr.land_acres,
               ROUND(SUM(cy.revenue_earned), 0) AS total_revenue,
               ROUND(SUM(cy.profit_loss), 0) AS total_profit
        FROM CropYield cy
        JOIN Farm f ON cy.farm_id = f.farm_id
        JOIN Farmer fr ON f.farmer_id = fr.farmer_id
        JOIN District d ON fr.district_id = d.district_id
        JOIN State s ON d.state_id = s.state_id
        GROUP BY fr.farmer_id
        ORDER BY total_profit DESC
        LIMIT 5
    """
    rows = conn.execute(sql).fetchall()
    print("\n🏆 TOP 5 MOST PROFITABLE FARMERS")
    print("=" * 80)
    print(f"{'Name':<20} {'District':<15} {'State':<15} {'Land(ac)':<10} {'Revenue(₹)':<15} {'Profit(₹)'}")
    print("-" * 80)
    for i, r in enumerate(rows, 1):
        print(f"{i}. {r[0]:<18} {r[1]:<15} {r[2]:<15} {r[3]:<10} {r[4]:>12,.0f}  {r[5]:>12,.0f}")


def query_soil_analysis(conn):
    """Analyze crop yield by soil type."""
    sql = """
        SELECT sl.soil_type, c.crop_name,
               ROUND(AVG(cy.yield_per_acre), 2) AS avg_yield,
               COUNT(*) AS records
        FROM CropYield cy
        JOIN Farm f ON cy.farm_id = f.farm_id
        JOIN Soil sl ON f.soil_id = sl.soil_id
        JOIN Crop c ON cy.crop_id = c.crop_id
        GROUP BY sl.soil_type, c.crop_name
        ORDER BY sl.soil_type, avg_yield DESC
    """
    rows = conn.execute(sql).fetchall()
    print("\n🪨 SOIL TYPE vs CROP YIELD")
    print("=" * 55)
    print(f"{'Soil Type':<15} {'Crop':<15} {'Avg Yield(qt/ac)':<20} {'Records'}")
    print("-" * 55)
    prev_soil = ""
    for r in rows:
        if r[0] != prev_soil:
            print()
            prev_soil = r[0]
        print(f"{r[0]:<15} {r[1]:<15} {r[2]:<20} {r[3]}")


def query_rainfall_yield_correlation(conn):
    """Show rainfall and yield data for correlation analysis."""
    sql = """
        SELECT w.rainfall_mm, cy.yield_per_acre,
               c.crop_name, cy.year,
               CASE w.drought WHEN 1 THEN 'Yes' ELSE 'No' END as drought
        FROM CropYield cy
        JOIN Weather w ON cy.weather_id = w.weather_id
        JOIN Crop c ON cy.crop_id = c.crop_id
        ORDER BY w.rainfall_mm DESC
    """
    rows = conn.execute(sql).fetchall()
    print("\n🌧️  RAINFALL vs YIELD DATA (for DS analysis)")
    print("=" * 65)
    print(f"{'Rainfall(mm)':<14} {'Yield(qt/ac)':<14} {'Crop':<12} {'Year':<6} {'Drought'}")
    print("-" * 65)
    for r in rows:
        print(f"{r[0]:<14} {r[1]:<14} {r[2]:<12} {r[3]:<6} {r[4]}")


def query_govt_scheme_impact(conn):
    """Show government scheme enrollment and disbursement."""
    sql = """
        SELECT gs.scheme_name, gs.benefit_type,
               COUNT(fs.farmer_id) AS enrolled,
               ROUND(SUM(fs.amount_received), 0) AS total_disbursed
        FROM FarmerScheme fs
        JOIN GovtScheme gs ON fs.scheme_id = gs.scheme_id
        GROUP BY gs.scheme_id
        ORDER BY total_disbursed DESC
    """
    rows = conn.execute(sql).fetchall()
    print("\n🏛️  GOVERNMENT SCHEME IMPACT")
    print("=" * 75)
    print(f"{'Scheme Name':<40} {'Type':<12} {'Farmers':<10} {'Total Disbursed(₹)'}")
    print("-" * 75)
    for r in rows:
        print(f"{r[0]:<40} {r[1]:<12} {r[2]:<10} {r[3]:>15,.0f}")


def query_year_over_year(conn):
    """Year-over-year production comparison."""
    sql = """
        SELECT cy.year, c.crop_name,
               ROUND(AVG(cy.yield_per_acre), 2) AS avg_yield,
               ROUND(SUM(cy.production_quintals), 1) AS total_production
        FROM CropYield cy
        JOIN Crop c ON cy.crop_id = c.crop_id
        GROUP BY cy.year, c.crop_name
        ORDER BY c.crop_name, cy.year
    """
    rows = conn.execute(sql).fetchall()
    print("\n📅 YEAR-OVER-YEAR PRODUCTION")
    print("=" * 60)
    print(f"{'Year':<6} {'Crop':<15} {'Avg Yield(qt/ac)':<20} {'Total Production(qt)'}")
    print("-" * 60)
    for r in rows:
        print(f"{r[0]:<6} {r[1]:<15} {r[2]:<20} {r[3]}")


# ─────────────────────────────────────────
# STEP 4: Stored Procedure Equivalents
# ─────────────────────────────────────────

def get_farmer_report(conn, farmer_id):
    """Complete report for a single farmer."""
    # Farmer details
    farmer = conn.execute("""
        SELECT fr.*, d.district_name, s.state_name
        FROM Farmer fr
        JOIN District d ON fr.district_id = d.district_id
        JOIN State s ON d.state_id = s.state_id
        WHERE fr.farmer_id = ?
    """, (farmer_id,)).fetchone()

    if not farmer:
        print(f"Farmer ID {farmer_id} not found!")
        return

    print(f"\n{'='*60}")
    print(f"  FARMER REPORT: {farmer[1]}")
    print(f"{'='*60}")
    print(f"  ID          : {farmer[0]}")
    print(f"  Age/Gender  : {farmer[2]} / {farmer[3]}")
    print(f"  Phone       : {farmer[4]}")
    print(f"  Location    : {farmer[8]}, {farmer[9]}")
    print(f"  Land        : {farmer[6]} acres")
    print(f"  Education   : {farmer[7]}")

    # Yields
    yields = conn.execute("""
        SELECT c.crop_name, cy.year, cy.area_sown_acres,
               cy.production_quintals, cy.yield_per_acre,
               cy.cost_of_cultivation, cy.revenue_earned, cy.profit_loss
        FROM CropYield cy
        JOIN Farm f ON cy.farm_id = f.farm_id
        JOIN Crop c ON cy.crop_id = c.crop_id
        WHERE f.farmer_id = ?
        ORDER BY cy.year DESC
    """, (farmer_id,)).fetchall()

    if yields:
        print(f"\n  📊 Crop History:")
        print(f"  {'Crop':<12} {'Year':<6} {'Area':<8} {'Prod(qt)':<10} {'Yield/ac':<10} {'Profit(₹)'}")
        print(f"  {'-'*65}")
        for y in yields:
            print(f"  {y[0]:<12} {y[1]:<6} {y[2]:<8} {y[3]:<10} {y[4]:<10} {y[7]:>10,.0f}")
        total_profit = sum(y[7] for y in yields)
        print(f"\n  Total Profit/Loss: ₹{total_profit:,.0f}")

    # Schemes
    schemes = conn.execute("""
        SELECT gs.scheme_name, fs.year, fs.amount_received
        FROM FarmerScheme fs
        JOIN GovtScheme gs ON fs.scheme_id = gs.scheme_id
        WHERE fs.farmer_id = ?
    """, (farmer_id,)).fetchall()

    if schemes:
        print(f"\n  🏛️ Govt Scheme Benefits:")
        for sc in schemes:
            print(f"  - {sc[0]} ({sc[1]}): ₹{sc[2]:,.0f}")


def recommend_crop(conn, soil_type, irrigation, rainfall_mm):
    """Simple crop recommendation based on conditions."""
    print(f"\n🌱 CROP RECOMMENDATION")
    print(f"   Soil: {soil_type} | Irrigation: {irrigation} | Rainfall: {rainfall_mm}mm")
    print("=" * 55)

    sql = """
        SELECT c.crop_name, c.season, c.water_req_mm,
               c.avg_price_per_quintal,
               AVG(cy.yield_per_acre) AS avg_yield
        FROM Crop c
        JOIN CropYield cy ON c.crop_id = cy.crop_id
        JOIN Farm f ON cy.farm_id = f.farm_id
        JOIN Soil sl ON f.soil_id = sl.soil_id
        WHERE sl.soil_type = ?
        GROUP BY c.crop_id
        ORDER BY avg_yield DESC
        LIMIT 5
    """
    rows = conn.execute(sql, (soil_type,)).fetchall()

    if rows:
        print(f"  Top crops for {soil_type} soil:")
        for i, r in enumerate(rows, 1):
            water_ok = "✅" if r[2] and r[2] <= rainfall_mm * 2 else "⚠️ "
            print(f"  {i}. {r[0]:<15} Season:{r[1]:<8} Price:₹{r[3]}/qt  Avg Yield:{r[4]:.1f}qt/ac {water_ok}")
    else:
        print("  No data available for this soil type yet.")


# ─────────────────────────────────────────
# STEP 5: Main Menu
# ─────────────────────────────────────────

def main():
    print("\n" + "="*60)
    print("   🌾 CROP YIELD & FARMER DATA SYSTEM 🌾")
    print("   Data Science DBMS Project")
    print("="*60)

    # Setup
    conn = setup_database()

    while True:
        print("\n" + "─"*50)
        print("  MAIN MENU")
        print("─"*50)
        print("  1.  View All Farmers")
        print("  2.  Most Profitable Crops")
        print("  3.  Drought Impact Analysis")
        print("  4.  Irrigation vs Yield")
        print("  5.  Top 5 Farmers by Profit")
        print("  6.  Soil Type Analysis")
        print("  7.  Rainfall-Yield Correlation Data")
        print("  8.  Government Scheme Impact")
        print("  9.  Year-over-Year Production")
        print("  10. Farmer Full Report")
        print("  11. Crop Recommendation")
        print("  12. Add New Farmer")
        print("  13. Add Crop Yield Record")
        print("  0.  Exit")
        print("─"*50)

        choice = input("  Enter choice: ").strip()

        if choice == "1":
            get_all_farmers(conn)

        elif choice == "2":
            query_most_profitable_crops(conn)

        elif choice == "3":
            query_drought_impact(conn)

        elif choice == "4":
            query_irrigation_vs_yield(conn)

        elif choice == "5":
            query_top_farmers(conn)

        elif choice == "6":
            query_soil_analysis(conn)

        elif choice == "7":
            query_rainfall_yield_correlation(conn)

        elif choice == "8":
            query_govt_scheme_impact(conn)

        elif choice == "9":
            query_year_over_year(conn)

        elif choice == "10":
            fid = input("  Enter Farmer ID (1-10): ").strip()
            get_farmer_report(conn, int(fid))

        elif choice == "11":
            print("  Available soils: Alluvial, Black, Red, Laterite, Sandy Loam")
            soil = input("  Enter soil type: ").strip()
            irr = input("  Enter irrigation (Canal/Tubewell/Drip/Rainwater): ").strip()
            rain = float(input("  Enter annual rainfall (mm): ").strip())
            recommend_crop(conn, soil, irr, rain)

        elif choice == "12":
            print("\n  Add New Farmer")
            name = input("  Name: ")
            age = int(input("  Age: "))
            gender = input("  Gender (Male/Female/Other): ")
            phone = input("  Phone: ")
            did = int(input("  District ID (1-10): "))
            land = float(input("  Land (acres): "))
            edu = input("  Education (None/Primary/Secondary/Graduate): ")
            add_farmer(conn, name, age, gender, phone, did, land, edu)

        elif choice == "13":
            print("\n  Add Crop Yield Record")
            farm_id = int(input("  Farm ID (1-10): "))
            crop_id = int(input("  Crop ID (1-10): "))
            weather_id = int(input("  Weather ID (1-10): "))
            year = int(input("  Year: "))
            area = float(input("  Area sown (acres): "))
            prod = float(input("  Production (quintals): "))
            fert = float(input("  Fertilizer used (kg): "))
            pest = float(input("  Pesticide used (litres): "))
            cost = float(input("  Cost of cultivation (₹): "))
            rev = float(input("  Revenue earned (₹): "))
            add_crop_yield(conn, farm_id, crop_id, weather_id, year, area, prod, fert, pest, cost, rev)

        elif choice == "0":
            print("\n  👋 Thank you! Closing database...")
            conn.close()
            break

        else:
            print("  ❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
