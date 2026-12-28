"""验算采用坐标积分、差商或显式力学关系，不读绘图层的预设读数。"""
import unittest
from math import pi,cos,sin,sqrt
from fractions import Fraction as F
from scipy.integrate import quad,dblquad
import numpy as np

class Math01(unittest.TestCase):
    def test_surface(self):
        # 用纬度积分直接算球面二角形。改变半径并独立对照圆盘。
        for r in (1,2,4):
            bands=[quad(lambda u:pi/2*r*r*cos(u),np.arcsin(h),np.arcsin(h+.5))[0] for h in (-1,-.5,0,.5)]
            np.testing.assert_allclose(bands,[pi*r*r/4]*4)
            self.assertAlmostEqual(sum(bands),quad(lambda v:2*pi*v,0,r)[0])
            self.assertAlmostEqual(4*sum(bands),4*pi*r*r)
    def test_lune_strip_and_annulus(self):
        # 独立用一条纬带两边的纬度积分验证，含靠近两极、跨越赤道的带子。
        for r in (1,2,4):
            for p,q in ((0,1/4),(1/4,1/2),(1/6,4/5),(15/16,1),(1/16,1/8)):
                angles=np.arcsin([1-2*q,1-2*p])
                b=quad(lambda t:pi*r*r*cos(t)/2,*angles)[0]
                self.assertAlmostEqual(b,pi/2*r*(q-p)*2*r)
                self.assertAlmostEqual(b,quad(lambda a:2*pi*a,r*sqrt(p),r*sqrt(q))[0])
            for t in (-.97,0,.6,.96):
                rho=r*sqrt(1-t*t)
                d=1e-6
                dl=r*(np.arcsin(t+d)-np.arcsin(t-d))
                self.assertAlmostEqual(2*r*d/dl,rho/r)
                self.assertAlmostEqual(pi*rho/2*dl,pi*r/2*2*r*d)
            self.assertAlmostEqual((4*pi*r*r)/(4*pi*(2*r)**2),1/4)

    def test_reverse_direction(self):
        # 三道迁移题。球面沿切线一阶变化、均匀流与取向反转。
        for angle in np.linspace(-.74,.93,12):
            p=2*np.array([cos(angle),sin(angle)])
            tangent=np.array([-sin(angle),cos(angle)])
            U=lambda z:4/np.linalg.norm(z)
            self.assertAlmostEqual(U(p),2)
            self.assertAlmostEqual((U(p+1e-5*tangent)-U(p-1e-5*tangent))/(2e-5),0)
        for length in (1,.5,.01):
            self.assertAlmostEqual(sum(4*i*length**2 for i in (-1,1,0,0,0,0))/length**3,0)
        for direction in (-1,1):
            # 法线确定角度走向，水流本身不取反。
            for r in (1,1.e-4):
                flow=lambda t:r*(1-r*r/2)*np.array([-sin(t),cos(t)])
                ds=lambda t:r*np.array([-sin(t),cos(t)])
                circ=quad(lambda t:flow(t)@ds(t),0,direction*2*pi)[0]
                self.assertAlmostEqual(circ/(pi*r*r),direction*(1 if r==1 else 2))

    def test_primitive(self):
        for x in (1,2,3,4,8):
            h=1e-5
            self.assertAlmostEqual((-1/(x+h)+1/(x-h))/(2*h),1/(x*x))
            f=lambda t:1/t**2
            for d in (.5,.1,.01):
                mean=quad(f,x,x+d)[0]/d
                self.assertLess(f(x+d),mean)
                self.assertLess(mean,f(x))
            self.assertAlmostEqual(quad(f,x,np.inf)[0],2*quad(f,2*x,np.inf)[0])
        parts=[quad(lambda x:4/x**2,i,j)[0] for i,j in ((1,2),(2,4),(4,8),(8,np.inf))]
        np.testing.assert_allclose(parts,[2,1,.5,.5])
        self.assertAlmostEqual(sum(parts),4)
    def test_gradient(self):
        p=np.array([2.,0,0]);h=1e-5
        U=lambda x:4/np.linalg.norm(x)
        grad=np.array([(U(p+h*b)-U(p-h*b))/(2*h) for b in np.eye(3)])
        B=np.array([[1/3,2/3,2/3],[2*sqrt(2)/3,-sqrt(2)/6,-sqrt(2)/6],[0,sqrt(.5),-sqrt(.5)]])
        np.testing.assert_allclose(B.T@B,np.eye(3),atol=1.e-12)
        np.testing.assert_allclose(B@(B.T@grad),[-1.,0,0],atol=1e-9)
        basis=np.array([[1,0,0],[0,1,0],[-.5,0,sqrt(.75)]])
        self.assertEqual(np.linalg.matrix_rank(basis),3)
        np.testing.assert_allclose(basis@grad,[-1,0,.5])
    def test_projected_measurements(self):
        p=np.array([2.,0.,0.]); h=1.e-5
        U=lambda q:4/np.linalg.norm(q)
        directions=np.array([[1,0,0],[0,1,0],[-.5,0,sqrt(3)/2]])
        slopes=np.array([(U(p+h*u)-U(p-h*u))/(2*h) for u in directions])
        obs=np.array([-1,0,F(1,2)],float)
        np.testing.assert_allclose(slopes,obs,atol=1.e-8)
        inferred=np.linalg.solve(directions,obs)
        np.testing.assert_allclose(inferred,[-1,0,0],atol=1.e-8)
        self.assertAlmostEqual(np.linalg.norm(inferred),1)
        # 重现漏掉第三方向的歧义；离开原平面才排除候选矢量。
        for z in [-2,-1,.5,1,2]:
            candidate=inferred+np.array([0,0,z])
            readings=directions@candidate
            np.testing.assert_allclose(readings[:2],obs[:2])
            self.assertAlmostEqual(readings[2]-obs[2],z*sqrt(3)/2)
            self.assertNotAlmostEqual(readings[2],obs[2])
        foot=slopes[2]*directions[2]
        self.assertAlmostEqual(float((inferred-foot)@directions[2]),0)
        self.assertAlmostEqual(float(np.linalg.norm(foot)),.5)

    def test_six_outward_faces(self):
        # 把沿 x 的例子换成三个分量同时变化的流场，独立对六个面数值积分。
        flow=lambda x,y,z:np.array([2+x+y*z,2*y-1+x*z,3-z+x*y])
        for h in [1,.5,.25]:
            flux=[]
            for j in range(3):
                for sign in (-1,1):
                    def normal(t,u):
                        pos=np.roll([sign*h,t,u],j)
                        return sign*flow(*pos)[j]
                    flux.append(dblquad(normal,-h,h,-h,h)[0])
            np.testing.assert_allclose(np.reshape(flux,(3,2)).sum(axis=1)/(2*h)**3,[1,2,-1])
            self.assertAlmostEqual(sum(flux)/(2*h)**3,2)

    def test_review_script(self):
        from script01 import story
        from sound15 import pieces
        from cuts import CUTS
        # 原片 177 与 231 两段各拆为两个镜头，内部锚点是第 184、239 句。
        anchors=[i for a in story for i in a['from_cues']]
        self.assertCountEqual(anchors,[i for f,i,n,*_ in CUTS if n==1]+[184,239])
        for i in anchors:
            self.assertEqual(next(n for ((f,lo,n,*_),(_,hi,*rest)) in zip(CUTS,CUTS[1:]) if lo<=i<hi),1)
        text=[s for scene in story for line in scene['lines'] for s,pause in pieces(line) if isinstance(s,str)]
        self.assertFalse(any('电场' in s or 'r' in s.lower() for s in text[:-1]))
        for j in (0,1,3):self.assertTrue(3.5<=story[-1]['lines'][j][1]<=4)
        self.assertIn('已经算完',story[0]['lines'][23][0][0])
        self.assertIn('六个面',story[9]['lines'][-1][0])
    def test_div_gauss(self):
        v=lambda x:2+x-x**3/2
        for h,net in [(F(1),4),(F(1,2),F(7,8))]:
            flux=(v(h)-v(-h))*(2*h)**2
            self.assertEqual(flux,net)
            self.assertEqual(flux/(2*h)**3,1-h*h/2)
        self.assertAlmostEqual((v(1e-5)-v(-1e-5))/2.e-5,1)
        self.assertEqual(v(0),2)
        self.assertAlmostEqual(quad(lambda x:1-1.5*x**2,-1,1)[0],v(1)-v(-1))
    def test_curl_stokes(self):
        def v(x,y):return np.array([-y,x])*(1-(x*x+y*y)/2)
        for r,x in [(1,1),(.5,7/4),(.0001,2)]:
            circ=quad(lambda a:v(r*cos(a),r*sin(a))@np.array([-r*sin(a),r*cos(a)]),0,2*pi)[0]
            self.assertAlmostEqual(circ/(pi*r*r),x)
        def boundary(a,b,fixed,vertical):
            return quad(lambda t:v(fixed,t)[1] if vertical else v(t,fixed)[0],a,b)[0]
        h=.61
        shared=boundary(-h,h,.25,True)
        self.assertGreater(shared,0)
        self.assertAlmostEqual(shared,-boundary(h,-h,.25,True))
        circ=boundary(-1,1,-h,False)+boundary(-h,h,1,True)+boundary(1,-1,h,False)+boundary(h,-h,-1,True)
        # z=g(x,y) 上的矢量面积元为 (-g_x,-g_y,1)dxdy，旋度仅含 z 分量。
        surf=dblquad(lambda y,x:2-2*(x*x+y*y),-1,1,-h,h)[0]
        self.assertAlmostEqual(circ,surf)
if __name__=='__main__':unittest.main()

