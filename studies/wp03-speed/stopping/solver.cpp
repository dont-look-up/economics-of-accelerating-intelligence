// Independent November-vintage reconstruction. C++17, no external libraries.
// Units: years, worker-equivalents, baseline annual earnings.
// Methods and decisions are documented in README.md and design.md.
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

using std::abs;
using std::exp;
using std::expm1;
using std::log;
using std::log1p;
using std::max;
using std::pow;
using Vec=std::vector<double>;

namespace {
constexpr int groups=3;
constexpr double weight[]={.3777,.4138,.2085}, scale[]={.7102,1.1440,.9787};
constexpr double adjusted[]={19.7497,14.6844,5.8586};
constexpr double rate[]={1.371473,1.266131,1.068394};
constexpr double exposure=.35, a0=.10, beta=.04, alpha=.60, sigma=1.5;
constexpr double chi=.293, target_exit=.07966, target_slope=2.82;
constexpr double all=exposure*(1-a0), cap=exposure*.30/4;
constexpr double tol=1e-9;

double sumprod(const double* x, const double* y=nullptr) {
    double s=0;
    for(int g=0;g<groups;++g) s+=weight[g]*x[g]*(y?y[g]:1);
    return s;
}
const double rho=sumprod(rate), mean_w=sumprod(scale), H=sumprod(scale,adjusted);

void ensure(bool ok,const std::string& msg) {
    if(!ok) throw std::runtime_error(msg);
}
double adoption(double k, double t) { return 1/(1+(1-a0)/a0*exp(-k*t)); }
double benefit(double k, int points=256) {
    // Simpson to 200 years and full-adoption tail. Test double resolution.
    const int n=200*points;
    long double s=0;
    for(int i=0;i<=n;++i) {
        const double t=double(i)/points;
        const double x=exp(-beta*t)*(adoption(k,t)-a0)/(1-a0);
        s+=((i==0||i==n)?1:(i%2?4:2))*x;
    }
    return (s/(3*points)+exp(-200*beta)/beta)/alpha;
}
struct Parameters {
    double gamma=43.78, lambda=59.11;
    double exit(double v) const {return chi/(1+exp(lambda*v-gamma));}
    double option(double v) const {
        const double x=gamma-lambda*v;
        return chi/lambda*(max(0.,x)+log1p(exp(-abs(x))));
    }
};
struct Fit {
    int iterations=0;
    double exit=0, slope=0, C_D=0, C_U=0, peak=0, peak_year=0;
    double min_r=rho, B=0, mass=0, residual=0, pending=0, error=0;
};

struct Solver {
    int frequency,end,terminal;
    double h,load,k,Z;
    Vec a,discount,arrivals,u,r,d,mu,rate_m,wage,j,v,next;
    std::array<int,groups> whole{};
    std::array<double,groups> fraction{};
    explicit Solver(int frequency_,int horizon,double load_,double speed,double guess):
        frequency(frequency_),end(frequency*horizon),terminal(end+45*frequency),
        h(1./frequency),load(load_),k(speed),Z(cap/load),a(terminal+1),
        discount(terminal+1),arrivals(terminal),u(terminal+1),r(terminal+1),
        d(terminal+1),mu(terminal+1),rate_m(terminal+1),wage(terminal+1),
        j(terminal+1),v(terminal+1,guess),next(terminal+1) {
        ensure(frequency>=20&&k>=.30&&load>0,"invalid grid");
        for(int i=0;i<=terminal;++i) {
            a[i]=adoption(k,i*h);
            if(i) arrivals[i-1]=exposure*(a[i]-a[i-1]);
            discount[i]=exp(-beta*i*h);
        }
        for(int g=0;g<groups;++g) {
            double T=-log1p(-beta*adjusted[g])/beta;
            whole[g]=int(T/h);
            fraction[g]=T-whole[g]*h;
        }
        v.back()=0;
    }

    void stocks(Parameters b) {
        for(int i=0;i<=terminal;++i) {
            double x=rho*u[i]/Z;
            rate_m[i]=x==0?rho:rho*(-expm1(-x)/x);
            mu[i]=b.exit(v[i]);
            wage[i]=pow((1-exposure)/(1-exposure+r[i]),1/sigma);
            if(i==terminal) break;
            double loss=mu[i]+rate_m[i], z=h*loss, f=-expm1(-z)/z;
            // Each arrival has a uniform time within this bin.
            double out=u[i]*(-expm1(-z))+arrivals[i]*(1-f);
            u[i+1]=u[i]*exp(-z)+arrivals[i]*f;
            r[i+1]=r[i]+out*rate_m[i]/loss;
            d[i+1]=d[i]+out*mu[i]/loss;
        }
    }

    void earnings() {
        // G[i] is the discounted trapezoidal sum from i until after the
        // longest prospective horizon. Continue the terminal wage flat.
        int last=terminal+*std::max_element(whole.begin(),whole.end())+1;
        Vec G(last+1);
        auto w=[&](int i){return wage[std::min(i,terminal)];};
        const double q=exp(-beta*h);
        for(int i=last-1;i>=0;--i)
            G[i]=q*G[i+1]+.5*h*(w(i)+q*w(i+1));
        std::fill(j.begin(),j.end(),0.);
        for(int g=0;g<groups;++g) {
            const double z=fraction[g],residual=exp(-beta*z),dx=exp(-beta*whole[g]*h);
            for(int i=0;i<=terminal;++i) {
                const int m=i+whole[g];
                const double ww=w(m)+(w(m+1)-w(m))*z/h;
                const double tail=.5*z*(w(m)+residual*ww);
                j[i]+=weight[g]*scale[g]*(G[i]-dx*(G[m]-tail));
            }
        }
    }

    void backward(Parameters b) {
        auto gain=[&](int i,double x) {
            return rate_m[i]*(j[i]/H-x)-beta*x+b.option(x);
        };
        // Implicit trapezoid. F'(x) = -rho_i - beta - mu(x).
        next[terminal]=0;
        double right=gain(terminal,0.);
        for(int i=terminal-1;i>=0;--i) {
            double rhs=next[i+1]+.5*h*right;
            double x=next[i+1];
            for(int it=0;it<10;++it) {
                double err=x-rhs-.5*h*gain(i,x);
                if(abs(err)<3.e-15) break;
                x-=err/(1+.5*h*(rate_m[i]+beta+b.exit(x)));
            }
            right=gain(i,x);
            ensure(abs(x-rhs-.5*h*right)<1.e-12 && x>=0,"Bellman step failed");
            next[i]=x;
        }
    }
    Fit solve(Parameters b, double damping=.10) {
        Fit s;
        for(int iter=1;iter<=1600;++iter) {
            stocks(b);
            earnings();
            backward(b);
            double res=0;
            for(int i=0;i<=end;++i) res=max(res,abs(next[i]-v[i]));
            if(res<tol) {
                s.iterations=iter;
                s.residual=res;
                break;
            }
            for(int i=0;i<=terminal;++i) v[i]+=damping*(next[i]-v[i]);
        }
        ensure(s.iterations>0,"fixed point did not converge");
        double exposure_time=0;
        for(int i=0;i<=terminal;++i) {
            ensure(u[i]>=0&&r[i]>=0&&d[i]>=0&&mu[i]>=0&&mu[i]<=chi&&rate_m[i]<=rho+1e-12,
                   "infeasible state");
            s.mass=max(s.mass,abs(u[i]+r[i]+d[i]-exposure*(a[i]-a0)));
            if(i>end) continue;
            const double area=h*u[i]*((i==0||i==end)?.5:1);
            s.C_D+=area*discount[i]*j[i]*mu[i];
            s.C_U+=area*discount[i]*mean_w*wage[i];
            s.slope+=area*mu[i]*b.lambda*(1-mu[i]/chi);
            exposure_time+=area;
            s.min_r=std::min(s.min_r,rate_m[i]);
            if(u[i]>s.peak) {s.peak=u[i];s.peak_year=h*i;}
        }
        s.slope/=exposure_time;
        s.exit=d[end]/all;
        s.pending=u[end]+exposure*(1-a[end]);
        s.B=benefit(k);
        s.error=abs(s.B-benefit(k,512));
        ensure(s.mass<1.e-8 && s.error<1.e-8 && std::isfinite(s.C_U+s.C_D+s.exit+s.slope),
               "accounting or quadrature check failed");
        return s;
    }
};

std::ofstream file(const std::string& path, const std::string& columns) {
    std::ofstream out(path);
    out.exceptions(std::ofstream::failbit|std::ofstream::badbit);
    out<<columns<<'\n'<<std::setprecision(14);
    return out;
}

Parameters calibrate(int n,int years,std::ofstream& logbook) {
    Parameters p;
    auto run=[&](Parameters b){
        return Solver(n,years,1,.30,.8).solve(b,.25);
    };
    for(int it=0;it<10;++it) {
        auto q=run(p);
        double x=q.exit-target_exit,y=q.slope-target_slope;
        logbook<<n<<','<<it<<','<<p.gamma<<','<<p.lambda<<','<<q.exit<<','<<q.slope
               <<','<<x<<','<<y<<'\n';
        if(max(abs(x),abs(y))<2.e-8) return p;
        const double eps=.001;
        auto l=run({p.gamma-eps,p.lambda}),r=run({p.gamma+eps,p.lambda});
        auto b=run({p.gamma,p.lambda-eps}),t=run({p.gamma,p.lambda+eps});
        double A=(r.exit-l.exit)/(2*eps),B=(t.exit-b.exit)/(2*eps);
        double C=(r.slope-l.slope)/(2*eps),D=(t.slope-b.slope)/(2*eps);
        double det=A*D-B*C;
        ensure(abs(det)>1.e-10,"local Jacobian singular");
        p.gamma-=(D*x-B*y)/det;
        p.lambda-=(-C*x+A*y)/det;
        ensure(p.lambda>0,"invalid calibration");
    }
    throw std::runtime_error("calibration failed");
}
} // namespace

int main(int argc,char** argv) try {
    ensure(argc==2,"pass output directory");
    const std::string base=std::string(argv[1])+"/";
    auto out=file(base+"paths.csv","n,years,rule,guess,load,speed,gamma,lambda,H,rho,exit,slope,CD,CU,peak,peak_year,min_r,B,pending,mass_error,B_error,V_residual,iterations");
    auto track=file(base+"trajectories.csv","year,speed,adoption,waiting,retrained,left,hazard,mu,wage,J,V");
    auto logbook=file(base+"refit.csv","n,step,gamma,lambda,exit,slope,exit_error,slope_error");
    for(int n:{40,80}) {
        const int T=n==40?100:150;
        Parameters refit=calibrate(n,T,logbook);
        for(std::string rule:{"printed","refit","other_start"}) {
            Parameters p=rule=="printed"?Parameters{}:refit;
            double initial=rule=="other_start"?.05:.80;
            for(double load:{1.,.5,2.,4.,6.}) {
                if(rule=="other_start" && load!=1.) continue;
                for(double k:{.30,1.,2.}) {
                    Solver sim(n,T,load,k,initial);
                    auto z=sim.solve(p);
                    out<<n<<','<<T<<','<<rule<<','<<initial<<','<<load<<','<<k<<','
                       <<p.gamma<<','<<p.lambda<<','<<H<<','<<rho<<','<<z.exit<<','
                       <<z.slope<<','<<z.C_D<<','<<z.C_U<<','<<z.peak<<','<<z.peak_year<<','
                       <<z.min_r<<','<<z.B<<','<<z.pending<<','<<z.mass<<','<<z.error
                       <<','<<z.residual<<','<<z.iterations<<'\n';
                    if(load==1. && n==40 && rule=="refit") {
                        for(int i=0;i<=30*n;i+=n/4)
                            track<<sim.h*i<<','<<k<<','<<sim.a[i]<<','<<sim.u[i]<<','
                                 <<sim.r[i]<<','<<sim.d[i]<<','<<sim.rate_m[i]<<','
                                 <<sim.mu[i]<<','<<sim.wage[i]<<','<<sim.j[i]<<','<<sim.v[i]<<'\n';
                    }
                }
            }
        }
        std::cerr<<"n="<<n<<", H="<<H<<", rho="<<rho<<", gamma="<<refit.gamma
                 <<", lambda="<<refit.lambda<<". Checks passed.\n";
    }
    return 0;
} catch(const std::exception& e) {
    std::cerr<<"Solver failed. "<<e.what()<<'\n';
    return 1;
}
