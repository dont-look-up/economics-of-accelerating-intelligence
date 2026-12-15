// Continuous time in months. All stocks are per baseline origin worker.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

namespace searchmodel {
using std::min;
using std::max;
using std::abs;

enum Slot { f0,a0,y0, f1,a1,y1, u,v, // six exposed stocks and two deviations
            WF,WE,WO, D0,D1,RR,E,G,AD,JD,ND,SV,HI,Vac,Gap,Direct,Loss,Added,
            W03,W07,C03,C07,X03,X07, HD,Agents,Done,
            N };
using State=std::array<double,N>;

struct Params {
    double T=12, D=.10, B=.06, h=.25, w=1., k=1., z=0., r=0.;
    double beta=.5, tau=3., rho=0., eta=0.;
    // q=0 selects a hard minimum. Otherwise q is the absolute power.
    int q=1;
    // Variants are activated separately.
    bool convex=false, heads=false, step=false;
    double common=0.;
    bool technical=false;
    double epsilon=1., n=.003, share=1.;
};

inline double old(const State& s){return s[f0]+s[a0];}
inline double entrant(const State& s){return s[f1]+s[a1];}
inline double focal(const State& s){return old(s)+entrant(s);}
inline double total(const State& s){return s[u]+focal(s);}

inline double labor(double A,double e){
    return (1.-.30*A)*std::pow(1.-.18*A,-e);
}
inline double reduction(double A,const Params& p){
    double P=1.-.18*A;
    return (.30*P-.18*p.epsilon*(1.-.30*A))*std::pow(P,-p.epsilon-1.)/p.T;
}

inline double profit_rule(double S,double B){
    // Positive root of v^2+Sv-2BS=0, reported relative to B.
    // Rationalization preserves precision when S is close to B.
    return 2.*B*(S-B)/(std::sqrt(S*S+8.*B*S)+S+2.*B);
}

inline double dispersion(double S,double V,int q){
    if (q==1) return (S-V)*(S-V)/(S+V);
    if (q==0) return abs(S-V);
    // Let e = (S-V)/(S+V), average scaled by the arithmetic mean.
    // log(PM/AM) = .5 log(1-e^2)-log(cosh(q atanh(e)))/q.
    double e=(S-V)/(S+V);
    double t=std::asinh((S-V)/(2.*std::sqrt(S*V)))*q*.5;
    double lcosh=2.*std::sinh(t)*std::sinh(t);
    double logratio=.5*std::log1p(-e*e)-std::log1p(lcosh)/q;
    return -(S+V)*std::expm1(logratio);
}

struct Step {
    Params p;
    bool active=true;
    // If an adoption schedule crosses the retirement rate, integrate
    // continuously on either side. Values match at the boundary.
    State operator()(double t,const State& s) const {
        State o{};
        double rate=active?1./p.T:0.;
        double d=p.D*rate, diverted=0., unavailable=0.;
        if(p.technical && active){
            double cut=reduction(t/p.T,p);
            d=max(0.,cut-p.n);
            double lost=min(p.n,max(cut,0.));
            diverted=p.share*lost;
            unavailable=(1.-p.share)*lost;
            o[Added]=max(0.,-cut);
        }
        double b=p.B+s[u], X=focal(s);
        double H=p.w*(s[f0]+s[f1]+p.k*(s[a0]+s[a1]));
        double S=b+H;
        double shift=s[u]+H;
        double response=p.convex?profit_rule(S,p.B):p.heads?s[u]+X:shift;
        double jobs=p.rho*(p.step?max(0.,X-.5*p.B):X*X/(p.B+X));
        double newjob=p.eta*rate/p.h;
        double target=p.beta*response+jobs+newjob;
        double dv=p.tau==0.?target:s[v];
        double V=p.B+dv;
        if(!(S>0. && V>0. && b>0. && std::isfinite(S+V))) throw std::runtime_error("stock domain");
        double gap=dispersion(S,V,p.q);
        double base=p.h*.5*(S+V-gap);
        double bonus=base*p.common*X/(p.B+X);
        double m=(base+bonus)/S;
        double first=p.r*rate*s[y0], second=p.r*rate*s[y1];
        o[u]=p.h*.5*(gap-shift-dv)+m*H-bonus;
        o[v]=p.tau==0.?0.:(target-dv)/p.tau;
        o[f0]=d+first-(p.w*m+p.z)*s[f0];
        o[a0]=p.z*s[f0]-p.k*p.w*m*s[a0];
        o[y0]=p.w*m*(s[f0]+p.k*s[a0])-first;
        o[f1]=diverted+second-(p.w*m+p.z)*s[f1];
        o[a1]=p.z*s[f1]-p.k*p.w*m*s[a1];
        o[y1]=p.w*m*(s[f1]+p.k*s[a1])-second;
        o[WF]=old(s);
        o[WE]=entrant(s);
        o[WO]=s[u];
        o[D0]=d;
        o[D1]=diverted;
        o[RR]=first+second;
        o[E]=H-X;
        o[G]=jobs;
        o[AD]=p.beta*(response-shift);
        o[JD]=newjob;
        o[ND]=2.*bonus/p.h;
        o[SV]=gap;
        o[HI]=p.h*.5*(shift+dv-gap)+bonus;
        o[Vac]=dv;
        o[Gap]=d+diverted+first+second-o[HI];
        o[Direct]=total(s);
        o[Loss]=unavailable;
        double e03=std::exp(-t*(std::log1p(.03)/12.));
        double e07=std::exp(-t*(std::log1p(.07)/12.));
        o[W03]=e03*total(s);
        o[W07]=e07*total(s);
        o[C03]=e03*old(s);
        o[C07]=e07*old(s);
        o[X03]=e03*X;
        o[X07]=e07*X;
        o[HD]=m*H;
        o[Agents]=phase_active(s,m,p);
        o[Done]=m*H-first-second;
        return o;
    }
    static double phase_active(const State& s,double m,const Params& p){
        return m*p.w*p.k*(s[a0]+s[a1]);
    }
};

inline double implied(const State& s,const Params& p){
    return ((2./p.h)*(s[D0]+s[D1]+s[RR]-total(s))+s[SV]-s[ND]-
            s[G]-s[AD]-s[JD]+p.tau*s[v])/(1.+p.beta)-s[E];
}

inline double residual(const State& s,const Params& p){
    return std::max({
        abs(old(s)+s[y0]-s[D0]),abs(entrant(s)+s[y1]-s[D1]),
        abs(total(s)-s[Gap]),abs(s[HI]+total(s)-s[D0]-s[D1]-s[RR]),
        abs(s[WF]+s[WE]+s[WO]-s[Direct]),abs(s[Direct]-implied(s,p)),
        abs(s[HD]-s[RR]-s[y0]-s[y1]),abs(s[Done]-s[y0]-s[y1]),
        abs(s[Vac]+p.tau*s[v]-p.beta*(s[Direct]+s[E])-s[G]-s[AD]-s[JD])});
}

inline void inspect(double t,const State& s,const Params& p){
    double A=min(t/p.T,1.);
    if(!std::all_of(s.begin(),s.end(),[](double x){return std::isfinite(x);}))
        throw std::runtime_error("finite");
    if(*std::min_element(s.begin(),s.begin()+u)<-2e-12 || p.B+s[u]<=0. || p.B+s[v]<=0.)
        throw std::runtime_error("negative cell");
    double check=p.technical?1.-labor(A,p.epsilon)+s[Added]-s[Loss]:p.D*A;
    if(abs(check-s[D0]-s[D1])>3e-9) throw std::runtime_error("arrival mass");
    if(residual(s,p)>3e-9) throw std::runtime_error("stock or accounting identity");
}

} // namespace
