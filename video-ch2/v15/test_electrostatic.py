"""从实验条件独立重算 02 的物理量。仅剪辑表测试会读取制作文件。"""
import math
from fractions import Fraction as F
import unittest
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

class Electrostatic02(unittest.TestCase):
    def test_charges(self):
        def force(Q,q,r):return F(4)*Q*q/r**2
        self.assertEqual([force(*z) for z in ((1,1,1),(1,1,2),(2,1,2),(2,2,2),(2,-2,2))],[4,1,2,4,-4])
        self.assertEqual([force(1,q,2)/q for q in [1,2,-1]],[1]*3)
        self.assertEqual(math.hypot(force(3,1,2),force(4,1,2)),5)
    def test_flux_bundle(self):
        for a in (.03,.1,.3):
            area=lambda d:(a*d)**2
            def flux(d):
                # 即使光束不够窄，也独立用立体角求真实方形截面的通量。
                s=math.sqrt(area(d))/2
                return 4*math.atan(s*s/(d*math.sqrt(d*d+2*s*s)))
            self.assertAlmostEqual(area(2),4*area(1))
            self.assertAlmostEqual(flux(1),flux(2))
            self.assertAlmostEqual(flux(2)/area(2),flux(1)/area(1)/4)
        for theta,expected in zip([0,60,90,120],[1,.5,0,-.5]):
            self.assertAlmostEqual(np.dot([1,0],[math.cos(math.radians(theta)),math.sin(math.radians(theta))]),expected)
    def test_spherical_gauss(self):
        weight=[]
        for j in range(12):
            weight.append(2*math.pi/22*quad(math.sin,j*math.pi/12,(j+1)*math.pi/12)[0])
        self.assertGreater(weight[6],weight[0])
        self.assertAlmostEqual(22*sum(weight),4*math.pi)
        # 点电荷位于高斯面内或面外。局部场不均匀，直接计算法向投影的球面积分。
        R=1.19
        def phi(q,d):
            return q*quad(lambda t:(R-d*t)*R**2/(R*R-2*R*d*t+d*d)**1.5,-1,1,epsabs=1e-11)[0]/2
        for k in (0,.56,-.56): self.assertAlmostEqual(phi(1,k),1)
        self.assertAlmostEqual(phi(1,-2.31),0)
        self.assertGreater(1/2.31**2,0)
        self.assertAlmostEqual(phi(1,-.56)+phi(1,.56)+phi(-1,0)+phi(1,-2.31),1)
    def test_concave_shell(self):
        # 在微锥边界和中心对符号变化逐段夹逼，检查三次穿过的法向符号。
        cases=[(0,0)]+[(.054*math.cos(t),.054*math.sin(t)) for t in np.arange(48)*math.pi/24]
        for u,v in cases:
            def f(x):
                lift=1.55*np.exp(-((x-1.25)/.47)**2)
                return (x/3)**2+((x*u+lift)**2+(x*v)**2)/1.21-1
            x=np.linspace(0,3.1,501)
            roots=[brentq(f,l,r) for l,r in zip(x,x[1:]) if f(l)*f(r)<0]
            signs=[int(np.sign(f(z+1e-5)-f(z-1e-5))) for z in roots]
            self.assertEqual(signs,[1,-1,1])
            self.assertEqual(sum(signs),1)
    def test_work(self):
        segments=[quad(lambda x:4/x**2,1+i/4,1+(i+1)/4)[0] for i in range(4)]
        np.testing.assert_allclose(segments,[4/5,8/15,8/21,2/7])
        self.assertAlmostEqual(sum(segments),2)
        self.assertEqual(F(1)+F(1,4),F(5,4))
        self.assertEqual(4-4/F(5,4),F(4,5))
        self.assertEqual(4*F(1,4)-F(4,5),F(1,5))
        vals=[sum(4/(1+i/n)**2/n for i in range(n)) for n in (4,8,32,128)]
        self.assertTrue(all(p>q>2 for p,q in zip(vals,vals[1:])))
    def test_path_independence(self):
        # 不借用动画的柱高。用三维笛卡尔坐标直接沿两条路径及往返段积分。
        def interval(a,b,curved):
            def density(r):
                beta=.74*math.sin(math.pi*(r-1))*curved
                d=.74*math.pi*math.cos(math.pi*(r-1))*curved
                h=np.array([math.cos(beta),math.sin(beta),0.])
                tangent=np.array([-h[1],h[0],0.])
                xyz=r*h
                velocity=h+r*d*tangent
                E=4*xyz/np.linalg.norm(xyz)**3
                self.assertAlmostEqual(E@tangent,0)
                return E@velocity
            return quad(density,a,b)[0]
        for a in np.arange(1,2,.125):
            self.assertAlmostEqual(interval(a,a+.125,1),interval(a,a+.125,0))
        self.assertAlmostEqual(interval(1,2,1),2)
        self.assertAlmostEqual(interval(2,4/3,0),-1)
        self.assertAlmostEqual(interval(4/3,2,0),1)
    def test_voltage(self):
        U=lambda x:quad(lambda r:4/r**2,x,np.inf)[0]
        np.testing.assert_allclose([U(d) for d in (1,2,4)],[4,2,1])
        for x in (1,2,4):
            for dx in (.5,.25,.125):
                mean=(U(x)-U(x+dx))/dx
                self.assertAlmostEqual(mean,4/(x*(x+dx)))
                self.assertLess(mean,4/x**2)
                self.assertGreater(mean,4/(x+dx)**2)
        self.assertEqual([4/F(t) for t in (4,3,2,1)],[1,F(4,3),2,4])
        for x,y in ((1,2),(4/3,3/2),(8/5,5/4)):
            self.assertAlmostEqual((U(x)-U(2))/(2-x),y)
        self.assertAlmostEqual(U(8/5),5/2)
        self.assertAlmostEqual(U(2)-U(3),2/3)
    def test_gradient(self):
        U=lambda p:4/np.linalg.norm(p)
        for p in (np.array([2.,0,0]),np.array([1.,-2.,.5])):
            field=4*p/np.linalg.norm(p)**3
            for t in np.linspace(0,2*math.pi,40):
                unit=np.array([math.cos(t)*math.cos(2*t),math.sin(t)*math.cos(2*t),math.sin(2*t)])
                slope=(U(p+unit*1e-5)-U(p-unit*1e-5))/2e-5
                self.assertAlmostEqual(slope,-field@unit)
    def test_negative_source(self):
        # 固定 |kQ|=4，向外为正。直接积分取 U(∞)=0，和同位置的正电荷对照。
        U=lambda r:quad(lambda x:-4/x**2,r,np.inf)[0]
        self.assertAlmostEqual(U(2),-2)
        self.assertAlmostEqual(U(1),-4)
        self.assertLess(U(1)-U(2),0)
        for r in [1,2]:
            outward=-(U(r+1.e-5)-U(r-1.e-5))/2.e-5
            self.assertAlmostEqual(outward,-4/r**2)
            self.assertAlmostEqual(outward*4*math.pi*r**2/(4*math.pi*4),-1)
    def test_source_ownership(self):
        from cuts import CUTS,old
        from script02 import story
        assigned=[key for entry in story for key in entry['from_cues']]
        self.assertCountEqual(assigned,[i for f,i,n,*rest in CUTS if n==2])
        self.assertEqual(sum(b[1]-a[1] for a,b in zip(CUTS,CUTS[1:])),len(old))
        for (a,i,*_), (b,j,*_) in zip(CUTS,CUTS[1:]):
            self.assertLessEqual(a/30,old[i-1][0])
            self.assertGreaterEqual(b/30,old[j-2][1])
if __name__=='__main__':unittest.main()

