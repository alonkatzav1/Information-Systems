from flask import Flask, request, render_template, redirect
import itertools
import math

app = Flask(__name__)
START = (0, 0)  # Starting point for the TSP route


# --- Helper Functions ---

def parse_locations(raw):
    """
    Parses a raw string of coordinates in the format [(x1,y1),(x2,y2),...].
    Returns a list of valid points or an error message.
    """
    if not raw:
        return None, None  # No input given, show home page

    try:
        points = eval(raw)  # Convert string to Python list/tuple structure

        # Validate structure
        if not isinstance(points, (list, tuple)) or len(points) == 0:
            raise ValueError

        parsed_points = []
        for p in points:
            # Each point must be a pair of two numbers
            if (
                not isinstance(p, (list, tuple))
                or len(p) != 2
                or not all(isinstance(x, (int, float)) for x in p)
            ):
                raise ValueError

            # Convert to float and store
            parsed_points.append((float(p[0]), float(p[1])))

        return parsed_points, None

    except Exception:
        # Any parsing error returns a generic error message
        return None, "Invalid input. Use format: [(x1,y1),(x2,y2),...]"


def tsp_brute_force(points):
    """
    Computes the shortest Traveling Salesman path using brute-force permutations.
    Returns the best visiting order and the total route distance.
    """
    best_order = None
    best_dist = None

    # Try every possible order of points
    for perm in itertools.permutations(points):
        total = 0
        cur = START

        # Sum distances between consecutive points
        for p in perm:
            total += math.dist(cur, p)
            cur = p

        # Add return distance to start
        total += math.dist(cur, START)

        # Update best result
        if best_dist is None or total < best_dist:
            best_dist = total
            best_order = perm

    return best_order, best_dist


# --- Main Route ---

@app.route('/')
def index():
    """
    Main route:
    - If no input is provided , show home page.
    - If input is provided , validate, compute TSP, and return results.
    """
    raw = request.args.get('locations')

    # No input , return home page
    if not raw:
        return render_template("home_page.html")

    # Validate input
    points, error = parse_locations(raw)
    if error:
        # Return a generic error message on invalid input
        return render_template(
            "results.html",
            error="Invalid input. Please enter coordinates in the correct format."
        )

    # Run TSP computation
    best_order, total_dist = tsp_brute_force(points)

    return render_template(
        "results.html",
        error=None,
        points=best_order,                # Only the visiting order of points
        total_distance=round(total_dist, 3)
    )


# --- 404 Handler ---

@app.errorhandler(404)
def not_found(e):
    """
    Redirects any unknown URL back to the home page.
    """
    return redirect('/')


# --- Run Application ---

if __name__ == "__main__":
    app.run(debug=True)  # Enable debug mode for development
