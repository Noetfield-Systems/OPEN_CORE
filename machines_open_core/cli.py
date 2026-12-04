import argparse,json,sys
from . import SPEC,invoke
def main():
    if len(sys.argv)>1 and sys.argv[1]=="verify":
        from .verify import main as verify_main
        return verify_main(sys.argv[2:])
    p=argparse.ArgumentParser();p.add_argument("machine",nargs="?");p.add_argument("input",nargs="?",default="-");p.add_argument("--list",action="store_true");a=p.parse_args()
    if a.list: print(json.dumps(SPEC,indent=2));return 0
    if not a.machine: p.error("machine required")
    try:
        if a.input=="-": raw=sys.stdin.read(2000001)
        else:
            with open(a.input,encoding="utf-8") as f: raw=f.read(2000001)
        if len(raw)>2000000: raise ValueError("input too large")
        print(json.dumps(invoke(a.machine,json.loads(raw)),indent=2));return 0
    except Exception as exc:
        print(json.dumps({"error":type(exc).__name__,"message":str(exc)}),file=sys.stderr);return 1
if __name__=="__main__": raise SystemExit(main())
