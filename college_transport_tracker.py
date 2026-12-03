"""
College Transport Expense and Usage Tracker
Course: Computational Thinking and Programming (2026CSAE100)

A menu-driven Python application that records college journeys, estimates and
tracks travel expenses, stores data in CSV files, and generates summaries.
Only Python's standard library is required.
"""

import csv
import os
from datetime import datetime
from collections import defaultdict

TRIPS_FILE = "transport_trips.csv"
DATE_FORMAT = "%Y-%m-%d"
VALID_MODES = ("College Bus", "Metro", "Auto", "Cab", "Bike", "Walk", "Other")


def ensure_data_file():
    """Create the CSV file with headings if it does not already exist."""
    if not os.path.exists(TRIPS_FILE):
        with open(TRIPS_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([
                "trip_id", "date", "student_name", "from_location",
                "to_location", "transport_mode", "distance_km",
                "expense", "purpose"
            ])


def load_trips():
    """Read all journey records from the CSV file."""
    ensure_data_file()
    trips = []
    with open(TRIPS_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                row["distance_km"] = float(row["distance_km"])
                row["expense"] = float(row["expense"])
                trips.append(row)
            except (ValueError, TypeError):
                # Ignore damaged rows instead of stopping the whole program.
                continue
    return trips


def save_trip(trip):
    """Append one journey record to the CSV file."""
    ensure_data_file()
    with open(TRIPS_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=[
            "trip_id", "date", "student_name", "from_location",
            "to_location", "transport_mode", "distance_km",
            "expense", "purpose"
        ])
        writer.writerow(trip)


def get_non_empty(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def get_positive_number(prompt, allow_zero=False):
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if value < 0 or (value == 0 and not allow_zero):
                print("Enter a valid non-negative number." if allow_zero
                      else "Enter a number greater than zero.")
                continue
            return round(value, 2)
        except ValueError:
            print("Invalid number. Please enter a numeric value.")


def get_date():
    while True:
        value = input("Journey date (YYYY-MM-DD, blank for today): ").strip()
        if not value:
            return datetime.now().strftime(DATE_FORMAT)
        try:
            parsed = datetime.strptime(value, DATE_FORMAT)
            if parsed.date() > datetime.now().date():
                print("Future journey dates are not allowed.")
                continue
            return parsed.strftime(DATE_FORMAT)
        except ValueError:
            print("Invalid date. Use YYYY-MM-DD, for example 2026-11-30.")


def choose_mode():
    print("\nTransport modes:")
    for number, mode in enumerate(VALID_MODES, start=1):
        print(f"{number}. {mode}")
    while True:
        choice = input("Choose mode number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(VALID_MODES):
            return VALID_MODES[int(choice) - 1]
        print("Invalid choice. Select a number from the list.")


def add_trip():
    print("\n--- Add College Journey ---")
    trips = load_trips()
    trip = {
        "trip_id": str(max([int(t["trip_id"]) for t in trips
                            if t["trip_id"].isdigit()] + [0]) + 1),
        "date": get_date(),
        "student_name": get_non_empty("Student name: "),
        "from_location": get_non_empty("Starting location: "),
        "to_location": get_non_empty("Destination: "),
        "transport_mode": choose_mode(),
        "distance_km": get_positive_number("Distance in km: ", allow_zero=True),
        "expense": get_positive_number("Expense in Rs.: ", allow_zero=True),
        "purpose": get_non_empty("Purpose (college, return, event, etc.): ")
    }
    save_trip(trip)
    print(f"\nJourney saved successfully. Trip ID: {trip['trip_id']}")


def display_trip(trip):
    print(
        f"ID: {trip['trip_id']} | Date: {trip['date']} | "
        f"{trip['from_location']} -> {trip['to_location']} | "
        f"Mode: {trip['transport_mode']} | "
        f"Distance: {trip['distance_km']:.2f} km | "
        f"Cost: Rs. {trip['expense']:.2f} | "
        f"Student: {trip['student_name']} | Purpose: {trip['purpose']}"
    )


def view_trips():
    trips = load_trips()
    print("\n--- All Recorded Journeys ---")
    if not trips:
        print("No journeys recorded yet.")
        return
    for trip in sorted(trips, key=lambda item: (item["date"], int(item["trip_id"]))):
        display_trip(trip)


def monthly_summary():
    trips = load_trips()
    if not trips:
        print("No data available. Add a journey first.")
        return
    month = input("Enter month (YYYY-MM), blank for current month: ").strip()
    if not month:
        month = datetime.now().strftime("%Y-%m")
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month. Use YYYY-MM.")
        return

    selected = [t for t in trips if t["date"].startswith(month)]
    if not selected:
        print(f"No journeys found for {month}.")
        return

    total_cost = sum(t["expense"] for t in selected)
    total_distance = sum(t["distance_km"] for t in selected)
    mode_cost = defaultdict(float)
    mode_count = defaultdict(int)
    for trip in selected:
        mode_cost[trip["transport_mode"]] += trip["expense"]
        mode_count[trip["transport_mode"]] += 1

    print(f"\n--- Monthly Summary: {month} ---")
    print(f"Number of journeys : {len(selected)}")
    print(f"Total distance    : {total_distance:.2f} km")
    print(f"Total expense     : Rs. {total_cost:.2f}")
    print(f"Average cost/trip : Rs. {total_cost / len(selected):.2f}")
    if total_distance:
        print(f"Average cost/km   : Rs. {total_cost / total_distance:.2f}")
    print("\nMode-wise breakdown:")
    for mode in sorted(mode_cost):
        print(f"  {mode:<12} {mode_count[mode]:>3} trip(s) | Rs. {mode_cost[mode]:.2f}")


def set_budget_alert():
    trips = load_trips()
    month = input("Enter month for budget check (YYYY-MM): ").strip()
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month. Use YYYY-MM.")
        return
    budget = get_positive_number("Enter monthly transport budget (Rs.): ", allow_zero=True)
    spent = sum(t["expense"] for t in trips if t["date"].startswith(month))
    print(f"Spent in {month}: Rs. {spent:.2f}")
    print(f"Budget          : Rs. {budget:.2f}")
    if spent > budget:
        print(f"ALERT: Budget exceeded by Rs. {spent - budget:.2f}.")
    elif budget == 0 and spent == 0:
        print("No spending recorded and budget is zero.")
    else:
        remaining = budget - spent
        print(f"Within budget. Remaining amount: Rs. {remaining:.2f}.")


def compare_modes():
    trips = load_trips()
    if not trips:
        print("No data available. Add a journey first.")
        return
    totals = defaultdict(lambda: {"cost": 0.0, "distance": 0.0, "trips": 0})
    for trip in trips:
        mode = trip["transport_mode"]
        totals[mode]["cost"] += trip["expense"]
        totals[mode]["distance"] += trip["distance_km"]
        totals[mode]["trips"] += 1

    print("\n--- Transport Mode Comparison ---")
    print("Mode           Trips    Total Cost       Cost / km")
    ranked = []
    for mode, data in totals.items():
        cost_per_km = data["cost"] / data["distance"] if data["distance"] else None
        shown = f"Rs. {cost_per_km:.2f}" if cost_per_km is not None else "N/A"
        print(f"{mode:<14} {data['trips']:<8} Rs. {data['cost']:<12.2f} {shown}")
        if cost_per_km is not None:
            ranked.append((cost_per_km, mode))
    if ranked:
        best = min(ranked)
        print(f"\nLowest recorded cost per km: {best[1]} (Rs. {best[0]:.2f}/km)")
        print("This comparison uses your recorded journeys; it is not a guaranteed fare quote.")


def route_summary():
    trips = load_trips()
    if not trips:
        print("No data available. Add a journey first.")
        return
    route_data = defaultdict(lambda: {"count": 0, "cost": 0.0})
    for trip in trips:
        route = (trip["from_location"], trip["to_location"])
        route_data[route]["count"] += 1
        route_data[route]["cost"] += trip["expense"]
    print("\n--- Frequently Used Routes ---")
    ranked = sorted(route_data.items(),
                    key=lambda item: (-item[1]["count"], item[0]))
    for (start, end), data in ranked:
        average = data["cost"] / data["count"]
        print(f"{start} -> {end}: {data['count']} journey(s), "
              f"average Rs. {average:.2f}/journey")


def export_monthly_report():
    trips = load_trips()
    month = input("Enter month to export (YYYY-MM): ").strip()
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month. Use YYYY-MM.")
        return
    selected = [t for t in trips if t["date"].startswith(month)]
    filename = f"transport_report_{month}.txt"
    with open(filename, "w", encoding="utf-8") as file:
        file.write(f"COLLEGE TRANSPORT REPORT - {month}\n")
        file.write("=" * 42 + "\n")
        file.write(f"Journeys: {len(selected)}\n")
        file.write(f"Total distance: {sum(t['distance_km'] for t in selected):.2f} km\n")
        file.write(f"Total expense: Rs. {sum(t['expense'] for t in selected):.2f}\n\n")
        for trip in selected:
            file.write(
                f"{trip['date']} | {trip['from_location']} -> {trip['to_location']} | "
                f"{trip['transport_mode']} | Rs. {trip['expense']:.2f}\n"
            )
    print(f"Report exported to {filename}.")


def main():
    ensure_data_file()
    while True:
        print("\n==============================================")
        print(" COLLEGE TRANSPORT EXPENSE & USAGE TRACKER")
        print("==============================================")
        print("1. Add a journey")
        print("2. View all journeys")
        print("3. Monthly expense and usage summary")
        print("4. Check monthly budget")
        print("5. Compare transport modes")
        print("6. Analyse frequently used routes")
        print("7. Export monthly report")
        print("0. Exit")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_trip()
        elif choice == "2":
            view_trips()
        elif choice == "3":
            monthly_summary()
        elif choice == "4":
            set_budget_alert()
        elif choice == "5":
            compare_modes()
        elif choice == "6":
            route_summary()
        elif choice == "7":
            export_monthly_report()
        elif choice == "0":
            print("Thank you for using the tracker. Goodbye!")
            break
        else:
            print("Invalid menu option. Please choose from 0 to 7.")


if __name__ == "__main__":
    main()
