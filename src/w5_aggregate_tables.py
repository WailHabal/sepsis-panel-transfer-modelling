from pathlib import Path
import argparse, subprocess, sys

def main():
    ap=argparse.ArgumentParser(description='Generate the public W5 modelling tables (T1-T3, S1-S3); surveillance/T4 are excluded.')
    ap.add_argument('--data',required=True); ap.add_argument('--config',default='config/modelling_config.json'); ap.add_argument('--out',default='outputs/reproduced')
    a=ap.parse_args(); runner=Path(__file__).with_name('run_modelling.py')
    subprocess.check_call([sys.executable,str(runner),'--data',a.data,'--config',a.config,'--out',a.out])
if __name__=='__main__': main()
