
from flask import Flask, render_template, request
from modules.truss_solver import analyze_truss

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    error = None

    if request.method == "POST":
        try:
            nodes_text = request.form["nodes"]
            members_text = request.form["members"]

            load_node = int(request.form["load_node"])
            load_value = float(request.form["load_value"])
            E = float(request.form["youngs_modulus"])
            A = float(request.form["area"])

            nodes = [
                tuple(map(float, line.split(",")))
                for line in nodes_text.strip().splitlines()
            ]

            members = [
                tuple(map(int, line.split(",")))
                for line in members_text.strip().splitlines()
            ]

            if not nodes or not members:
                raise ValueError("Enter nodes and members.")

            if not 0 <= load_node < len(nodes):
                raise ValueError("Invalid loaded node.")

            if E <= 0 or A <= 0:
                raise ValueError("E and area must be positive.")

            for start, end in members:
                if not (0 <= start < len(nodes) and
                        0 <= end < len(nodes) and start != end):
                    raise ValueError("Invalid member connection.")

            loads = {2 * load_node + 1: load_value}

            # Example support conditions:
            # Node 0 pinned; last node roller in vertical direction.
            restrained_dofs = [0, 1, 2 * (len(nodes) - 1) + 1]

            displacements, reactions, forces = analyze_truss(
                nodes, members, E, A, loads, restrained_dofs
            )

            result = {
                "forces": forces,
                "displacements": displacements,
                "reactions": reactions
            }

        except Exception as exc:
            error = str(exc)

    return render_template(
        "index.html",
        result=result,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)
