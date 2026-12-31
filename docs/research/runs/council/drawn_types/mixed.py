"""The middle way in README.md, on practice cards: python3 mixed.py DIR MAKER..., of what `bits --doubles types,mixed` wrote."""
import importlib.util, pathlib, sys
at = pathlib.Path(__file__).resolve().parent.parent / "reading" / "bits.py"
s=importlib.util.spec_from_file_location("rb",at); B=importlib.util.module_from_spec(s); s.loader.exec_module(B)
def of(folder, maker):
    a,ss=B.load(folder,maker)
    return {w:B.over(ss,a,list(w),["F by the pot"],0,1.0,0.0)[:,0] for w in ("GTDR","GaDR","GbDR","T","a","b","G","D","R")}
if __name__=="__main__":
    mk=sys.argv[2:]; got=dict(zip(mk,B.side_by_side(of,[(sys.argv[1],m) for m in mk])))
    say=lambda x:f"{x[0]:+.4f} ± {x[1]:.4f}"
    print(f"{'':40}"+"".join(f"{m:>18}" for m in mk)+f"{'all alike':>18}")
    for w in ("GTDR","G","T","D","R","a","b"): print(f"{'lose: '+w:40}"+"".join(f"{got[m][w].mean():18.4f}" for m in mk))
    for n,(x,y) in {"drawn less today":("GaDR","GTDR"),"mixed less today":("GbDR","GTDR"),"mixed less drawn":("GbDR","GaDR"),"T alone, mixed less today":("b","T")}.items():
        e=[B.mean(got[m][x]-got[m][y]) for m in mk]; print(f"{n:40}"+"".join(f"{say(i):>18}" for i in e)+f"{say(B.together(e)):>18}")
