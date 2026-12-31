"""Internal cylindrical feature with position tolerance at MMC; mm."""
from decimal import Decimal as D

def hole_mmc(mmc,lmc,actual,position_at_mmc):
    m,l,a,t=map(lambda x:D(str(x)),(mmc,lmc,actual,position_at_mmc))
    if not all(x.is_finite() for x in (m,l,a,t)) or not (0<m<=a<=l and 0<=t<m):
        raise ValueError("Invalid hole size or tolerance")
    bonus=a-m
    return bonus,t+bonus,m-t

if __name__=="__main__":
    bonus,total,vc=hole_mmc("10","10.2","10.15","0.1")
    assert (bonus,total,vc)==(D("0.15"),D("0.25"),D("9.9"))
    print(f"Bonus: {bonus}; allowed diametral position: {total}; virtual condition: {vc} mm")
