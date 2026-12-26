from flask import Flask, render_template, request, session, redirect, url_for

app = Flask(__name__)
app.secret_key = "super-secret-cube-timer-key-9482"


def parse_solve(raw_time: str, plus_two: bool):
    cleaned = (raw_time or "").strip()
    if not cleaned:
        return None
    if cleaned.upper() == "DNF":
        return {"time": "DNF", "plus2": False}

    if ":" in cleaned:
        parts = cleaned.split(":")
        if len(parts) != 2:
            raise ValueError("Invalid minute format")
        minutes = int(parts[0])
        seconds = float(parts[1])
        if minutes < 0 or seconds < 0 or seconds >= 60:
            raise ValueError("Invalid minute/second values")
        value = minutes * 60.0 + seconds
    else:
        value = float(cleaned)
        if value < 0:
            raise ValueError("Time cannot be negative")

    total = round(value + (2.0 if plus_two else 0.0), 2)
    return {"time": total, "plus2": bool(plus_two)}


def solve_values(solves: list):
    return [s["time"] if isinstance(s, dict) else s for s in solves]


def format_time(val):
    if val is None or val == "DNF":
        return val
    seconds = round(float(val), 2)
    if seconds >= 60:
        mins = int(seconds // 60)
        rem = round(seconds - mins * 60, 2)
        if rem >= 60.0:
            mins += 1
            rem = 0.0
        return f"{mins}:{rem:05.2f}"
    return f"{seconds:.2f}"


def calc_mean_any(values):
    if not values:
        return None
    if any(v == "DNF" for v in values):
        return "DNF"
    return round(sum(values) / len(values), 2)


def calc_mean(values):
    if len(values) < 3:
        return None
    return calc_mean_any(values)


def calc_trimmed_avg(values):
    # Standard Ao5: drop 1 best and 1 worst among 5 values
    if len(values) < 5:
        return None
    dnf_count = sum(1 for v in values if v == "DNF")
    if dnf_count >= 2:
        return "DNF"
    numeric = sorted(v for v in values if v != "DNF")
    # If 1 DNF is present, it is dropped as worst; among the 4 numeric solves,
    # drop 1 best (lowest) and 1 worst (highest).
    trimmed = numeric[1:-1]
    return round(sum(trimmed) / len(trimmed), 2)


def get_best_worst_indices(mode: str, values: list):
    if not values:
        return set(), set()
    if mode == "ao5" and len(values) <= 3:
        return set(), set()

    dnfs = [i for i, v in enumerate(values) if v == "DNF"]
    numeric_indices = [i for i, v in enumerate(values) if v != "DNF"]

    best_idx = set()
    worst_idx = set()

    if numeric_indices:
        min_val = min(values[i] for i in numeric_indices)
        best_idx = {i for i in numeric_indices if values[i] == min_val}

    if dnfs:
        worst_idx = set(dnfs)
    elif numeric_indices:
        max_val = max(values[i] for i in numeric_indices)
        worst_idx = {i for i in numeric_indices if values[i] == max_val}

    if len(values) > 1 and best_idx == worst_idx:
        worst_idx = set()

    return best_idx, worst_idx


def compute_stats(mode: str, solves: list):
    values = solve_values(solves)
    if mode not in ("mo3", "ao5"):
        return {
            "current": None,
            "live_mean": None,
            "bpa": None,
            "wpa": None,
            "show_bpa_wpa": False,
        }

    max_solves = 3 if mode == "mo3" else 5
    calc_fn = calc_mean if mode == "mo3" else calc_trimmed_avg

    current = calc_fn(values) if len(values) == max_solves else None

    if len(values) >= max_solves:
        return {
            "current": current,
            "live_mean": None,
            "bpa": None,
            "wpa": None,
            "show_bpa_wpa": False,
        }

    if mode == "mo3":
        live_mean = calc_mean_any(values) if len(values) >= 2 else None
        return {
            "current": None,
            "live_mean": live_mean,
            "bpa": None,
            "wpa": None,
            "show_bpa_wpa": False,
        }

    # Ao5: only show BPA and WPA after the 4th solve has been inputted
    show_bpa_wpa = len(values) >= 4
    if not show_bpa_wpa:
        return {
            "current": None,
            "live_mean": None,
            "bpa": None,
            "wpa": None,
            "show_bpa_wpa": False,
        }

    remaining = max_solves - len(values)
    numeric_solves = [v for v in values if v != "DNF"]
    bpa = calc_fn(values + [0.0] * remaining)

    if "DNF" in values:
        wpa = "DNF"
    elif numeric_solves:
        slowest = max(numeric_solves)
        wpa = calc_fn(values + [slowest] * remaining)
    else:
        wpa = None

    return {
        "current": None,
        "live_mean": None,
        "bpa": bpa,
        "wpa": wpa,
        "show_bpa_wpa": True,
    }


@app.route("/", methods=["GET", "POST"])
@app.route("/home", methods=["GET", "POST"])

def index():
    session.setdefault("mode", None)
    session.setdefault("solves", [])
    error = None

    if request.method == "POST":
        action = request.form.get("action", "add")

        if action == "set_mode":
            new_mode = request.form.get("mode")
            if new_mode in ("mo3", "ao5"):
                if new_mode != session.get("mode"):
                    session["mode"] = new_mode
                    session["solves"] = []
            return redirect(url_for("index"))

        if action == "clear_mode":
            session["mode"] = None
            session["solves"] = []
            return redirect(url_for("index"))

        if action == "reset":
            session["solves"] = []
            return redirect(url_for("index"))

        if action == "add":
            mode = session.get("mode")
            if mode not in ("mo3", "ao5"):
                error = "Choose Mo3 or Ao5 first."
            else:
                max_solves = 3 if mode == "mo3" else 5
                if len(session["solves"]) < max_solves:
                    try:
                        parsed = parse_solve(
                            request.form.get("solve_time", ""),
                            request.form.get("plus2") == "on",
                        )
                        if parsed is None:
                            error = "Enter a time (like 12.34 or 1:10.55) or DNF."
                        else:
                            solves = list(session["solves"])
                            solves.append(parsed)
                            session["solves"] = solves
                            return redirect(url_for("index"))
                    except ValueError:
                        error = "Invalid time. Enter seconds (12.34), m:ss.xx (1:10.55), or DNF."

    mode = session.get("mode")
    solves = session["solves"]
    values = solve_values(solves)
    max_solves = 3 if mode == "mo3" else (5 if mode == "ao5" else None)
    stats = compute_stats(mode, solves)

    best_idx, worst_idx = get_best_worst_indices(mode, values)
    formatted_solves = []
    for idx, entry in enumerate(solves):
        is_dict = isinstance(entry, dict)
        val = entry["time"] if is_dict else entry
        has_plus2 = bool(is_dict and entry.get("plus2"))
        label = format_time(val)
        if has_plus2 and val != "DNF":
            label = f"{label}+"
        if idx in best_idx or idx in worst_idx:
            label = f"({label})"
        formatted_solves.append(label)

    formatted_stats = {
        "current": format_time(stats["current"]),
        "live_mean": format_time(stats["live_mean"]),
        "bpa": format_time(stats["bpa"]),
        "wpa": format_time(stats["wpa"]),
        "show_bpa_wpa": stats["show_bpa_wpa"],
    }

    return render_template(
        "index.html",
        mode=mode,
        solves=formatted_solves,
        max_solves=max_solves,
        stats=formatted_stats,
        error=error,
    )


@app.route("/about")
def info():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)