import socket, sys
sys.path.insert(0, 'D:\\AI Agent Automations\\Shared\\projects\\primordial-paradox\\tools')
import ci_cost_gate
ci_cost_gate.EgressWatch().install()
try:
    socket.create_connection(('93.184.216.34', 80), timeout=1)
except ci_cost_gate.Egress:
    print('refused')
else:
    print('connected')
