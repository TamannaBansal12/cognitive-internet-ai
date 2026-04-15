from router.router import route
from utils.helpers import execute_agent

def process_packets(packets):
    all_results = []

    for packet in packets:
        agents = route(packet)

        outputs = []

        for agent in agents:
            try:
                result = execute_agent(agent, packet["task"])
            except Exception as e:
                result = f"Error: {str(e)}"

            outputs.append({
                "agent": agent,
                "output": result
            })

        all_results.append({
            "packet_id": packet["id"],
            "task": packet["task"],
            "agents_used": agents,
            "outputs": outputs
        })

    return all_results
