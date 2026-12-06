"""Streamlit entry point. Run using the Replit Run button or the README command."""
import csv
import io
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from engine import METHODS, decide
from fixtures import CASES, fixture

st.set_page_config(page_title="Pente | Search lab", layout="wide")
board_widget = components.declare_component("pente_board", path=str(Path(__file__).parent/"board"))
ss = st.session_state


def reset(name, size, tournament):
    """Load a fresh snapshot and invalidate old clicks and comparison results."""
    ss.game, _ = fixture(name, size, tournament)
    ss.start_case = name
    ss.history = []
    ss.comparison = []
    ss.revision = ss.get("revision", 0)+1
    ss.last = -1


def place(move, actor, result=None):
    """Apply one legal placement and append human-readable history."""
    old = ss.game
    ss.game = old.play(move)
    r, c = move
    ss.last = r*old.size+c
    ss.revision += 1
    ss.comparison = []
    ss.history.append(dict(turn="White" if old.turn == 1 else "Black",
                           actor=actor, row=r+1, column=c+1,
                           pairs_gained=sum(ss.game.pairs)-sum(old.pairs),
                           nodes=(result or {}).get("nodes"), ms=(result or {}).get("ms")))


def to_csv(rows):
    """Serialize like-shaped records with headers for spreadsheet use."""
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


if "game" not in ss:
    reset("New game", 9, False)
st.title("Pente")
with st.sidebar:
    st.header("Board setup")
    size = st.selectbox("Board size", [7, 9, 11, 19], index=1)
    case = st.selectbox("Starting position", list(CASES))
    pro = st.checkbox("Tournament opening", help="White's second move must be outside the central 5 × 5.")
    if st.button("Load / restart board"):
        reset(case, size, pro)
        st.rerun()
    st.header("Search settings")
    method = st.selectbox("Computer player", METHODS, index=1)
    depth = st.select_slider("Search depth (plies)", [1, 2, 3], value=2)
    st.caption("Each decision has an 8-second limit. Lower search depth after a timeout.")

game = ss.game
left, right = st.columns([1.4, 1])
with left:
    st.subheader(ss.start_case)
    st.write(f"{game.size} × {game.size} · White pairs {game.pairs[0]} · Black pairs {game.pairs[1]}")
    status = {1:"White wins", -1:"Black wins", 0:"Draw"}.get(game.outcome)
    st.write(status or ("White to play" if game.turn == 1 else "Black to play"))
    cells = [game.stones.get((r,c), 0) for r in range(game.size) for c in range(game.size)]
    click = board_widget(size=game.size, cells=cells, last=ss.last, revision=ss.revision,
                         locked=game.outcome is not None, default=None, key="board")
    if click and click["revision"] == ss.revision:
        move = (click["r"], click["c"])
        if game.legal(move):
            place(move, "Human")
            st.rerun()
        else:
            st.warning("Opening restriction: start at the centre; tournament White's second move must be outside the central 5 × 5.")
    st.caption("Click an empty intersection for the side to move. Use Computer move to give the next turn to the selected engine.")
with right:
    st.subheader("Search")
    if st.button("Computer move", disabled=status is not None):
        with st.spinner("Searching legal continuations…"):
            result = decide(game, method, depth)
        if result["move"] is None:
            st.warning("Search timed out. Reduce the settings and try again.")
        else:
            place(result["move"], method, result)
            st.rerun()
    if st.button("Compare all on this position", disabled=status is not None):
        rows = []
        bar = st.progress(0)
        for i, engine in enumerate(METHODS, 1):
            row = decide(game, engine, depth)
            move = row.pop("move")
            row["row"], row["column"] = (move[0]+1, move[1]+1) if move else (None,None)
            row.update(size=game.size, root=ss.start_case, played=len(ss.history),
                       position=" ".join(map(str,cells)), white_pairs=game.pairs[0],
                       black_pairs=game.pairs[1], turn=game.turn, ply=game.ply,
                       tournament=game.tournament)
            rows.append(row)
            bar.progress(i/len(METHODS))
        ss.comparison = rows
    if ss.comparison:
        rows = ss.comparison
        st.table([{k:r[k] for k in ("method","row","column","ms","nodes","score","status")} for r in rows])
        st.caption("Rows and columns start at 1. Both engines use the same white-positive score.")
        st.download_button("Export comparison CSV", to_csv(rows), "comparison.csv", "text/csv")
    st.subheader("Move history")
    if ss.history:
        st.dataframe(ss.history, hide_index=True)
        st.download_button("Export moves CSV", to_csv(ss.history), "moves.csv", "text/csv")
    else:
        st.caption("Your first move will appear here.")

with st.expander("Experiment results"):
    st.write("Compare measured means for the same tactical case across board sizes.")
    example = st.selectbox("Included run", ["Depth 1", "Depth 2"])
    folder = "example_results" if example == "Depth 1" else "example_depth2"
    supplied = st.file_uploader("Or open a summary.csv produced by benchmark.py", type="csv")
    try:
        if supplied is None:
            source = Path(__file__).resolve().parents[1]/"data"/folder/"summary.csv"
            content = source.read_text(encoding="utf-8")
        else:
            content = supplied.getvalue().decode("utf-8-sig")
        records = list(csv.DictReader(io.StringIO(content)))
        if not records:
            raise ValueError("The file contains no experiment rows.")
        name = st.selectbox("Tactical case", sorted({r["case"] for r in records}))
        metrics = {"Mean decision time (ms)": "mean_ms",
                   "Mean traced peak memory (MiB)": "mean_peak_MiB",
                   "Tactical success (%)": "tactical_success_pct",
                   "Mean positions visited": "mean_nodes"}
        label = st.selectbox("Measure", list(metrics))
        points = [{"Board width":int(r["size"]), label:float(r[metrics[label]]),
                   "Method":r["method"]} for r in records
                  if r["case"] == name and r[metrics[label]]]
        if points:
            st.line_chart(points, x="Board width", y=label, color="Method")
        else:
            st.info("No completed measurements for this selection.")
        st.download_button("Download displayed experiment dataset",content,"summary.csv","text/csv")
    except (KeyError,ValueError,UnicodeError,OSError) as exc:
        st.error(f"Cannot read this experiment summary: {exc}")

