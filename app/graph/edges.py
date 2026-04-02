from app.graph.state import GraphState

def route_after_inventory(state: GraphState) -> str:
    if state.get("error"):
        return "handle_error"
    if state.get("inventory_decision") == "order":
        return "review_node"
    if state.get("inventory_decision") == "do not order":
        return "review_node"

    return "END"

def route_after_review(state: GraphState) -> str:
    if state.get("review_status"):
        return "END"
    if state.get("retry_count",0) < 3:
        return "inventory_node"
    return "END"

