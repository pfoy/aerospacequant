"""Print the macOS per-user LaunchAgent plist. Installation is a separate step."""
import plistlib
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
runs = root/'.runs'
agent = dict(Label='com.aerospacequant.product-refresh',
             ProgramArguments=[sys.executable,'-B',str(root/'scripts/product_refresh.py'),'--stage'],
             WorkingDirectory=str(root), StartCalendarInterval=dict(Hour=22,Minute=58),
             StandardOutPath=str(runs/'product-agent.log'),StandardErrorPath=str(runs/'product-agent.err'),
             ProcessType='Background')
sys.stdout.buffer.write(plistlib.dumps(agent))
