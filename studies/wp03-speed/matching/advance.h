#pragma once
#include "model.h"

namespace searchmodel {

// Dormand-Prince order five. No adaptive censoring of poorly fitting dates.
// Re-evaluate the one-sided derivatives on both sides of each calendar break.
template<class... D>
inline State evolve(const State& x,double h,const D&... items){
    State r{};
    for(int i=0;i<N;++i) r[i]=x[i]+h*((items.first*items.second[i])+...);
    return r;
}
struct Part {double first; const State& second;};
struct Tick {State end; State f; State g;};
inline Tick fifth(const Step& fun,const State& y,double t,double h){
    const State a=fun(t,y);
    const State b=fun(t+h/5.,evolve(y,h,Part{1./5.,a}));
    const State c=fun(t+3.*h/10.,evolve(y,h,Part{3./40.,a},Part{9./40.,b}));
    const State d=fun(t+4.*h/5.,evolve(y,h,Part{44./45.,a},Part{-56./15.,b},Part{32./9.,c}));
    const State e=fun(t+8.*h/9.,evolve(y,h,Part{19372./6561.,a},Part{-25360./2187.,b},
                       Part{64448./6561.,c},Part{-212./729.,d}));
    const State f=fun(t+h,evolve(y,h,Part{9017./3168.,a},Part{-355./33.,b},Part{46732./5247.,c},
                      Part{49./176.,d},Part{-5103./18656.,e}));
    const State end=evolve(y,h,Part{35./384.,a},Part{500./1113.,c},Part{125./192.,d},
                           Part{-2187./6784.,e},Part{11./84.,f});
    return {end,a,fun(t+h,end)};
}

struct Peak {
    double height=0.,when=0.,monthly=0.;
    void record(double t,double y){
        if(y>height+1e-15){height=y;when=t;}
    }
    void add(double t,double h,double x,double y,double f,double g){
        // Hermite cubic on [0,1] with endpoint derivatives h*f and h*g.
        record(t+h,y);
        double delta=y-x, a=h*(f+g)-2.*delta, b=3.*delta-h*(2.*f+g), c=h*f;
        auto root=[&](double s){
            if(s>0. && s<1.) record(t+s*h,x+s*(c+s*(b+s*a)));
        };
        if(std::abs(a)<1e-24){
            if(std::abs(b)>1e-24) root(-c/(2.*b));
        }else{
            double det=b*b-3.*a*c;
            if(det>=0.){
                double r=-b-std::copysign(std::sqrt(det),b);
                root(r/(3.*a));
                if(r!=0.) root(c/r);
            }
        }
    }
};

struct Detail {
    State s{};
    Peak excess,cohort,ordinary,trough;
    double maxerr=0.,tail=0.,stop=0.;
    std::map<int,State> history;
};

inline double remainder(const Params& p,const State& s){
    const double nope=std::numeric_limits<double>::infinity();
    if(p.q==0){
        // Only the unweighted, unassisted minimum is sent to this routine.
        if(p.beta<=0. || p.w!=1. || p.k!=1. || p.common>0. || p.convex ||
           p.rho!=0. || p.eta!=0. || p.heads) return nope;
        if(s[u]<-1e-12 || s[v]<-1e-12) throw std::runtime_error("minimum domain");
        return (p.tau*std::log(2.)+2./(p.h*p.beta))*std::abs(total(s));
    }
    if(p.q>64 || p.h<.125 || p.h>.375 || (p.tau>0. && (p.tau<1. || p.tau>6.)) ||
       p.w<1. || p.w>1.6 || p.k<.5 || p.k>1. || p.rho>4. || p.common>.6 ||
       p.beta>1. || p.beta<0.) return nope;
    double a=.5*p.h;
    double norm=std::hypot(s[u],std::sqrt(a*p.tau)*s[v])+256.*abs(focal(s));
    if(norm>1.e-7*p.B) return nope;
    return norm/(.30*a);
}

inline std::vector<double> switches(const Params& p){
    std::vector<double> r;
    if(!p.technical) return r;
    double left=0.,right=p.T;
    double first=reduction(left,p)-p.n;
    if(first*(reduction(1.,p)-p.n)<0.){
        for(int i=0;i<62;++i){
            double mid=(left+right)/2.;
            if((reduction(mid/p.T,p)-p.n)*first>=0.) left=mid;
            else right=mid;
        }
        r.push_back((left+right)/2.);
    }
    return r;
}

inline Detail simulate(const Params& p,int per,bool history=false,double tol=1e-11,int through=60){
    if(per<1 || p.T<1 || p.T!=int(p.T)) throw std::runtime_error("clock");
    Detail out;
    Step fun{p,true};
    State s{};
    if(history) out.history[0]=s;
    auto dates=switches(p);
    auto interval=[&](double t,double h){
        Tick part=fifth(fun,s,t,h);
        auto update=[&](Peak& peak,auto g){
            peak.add(t,h,g(s),g(part.end),g(part.f),g(part.g));
        };
        update(out.excess,total);
        update(out.cohort,focal);
        update(out.ordinary,[](const State& s){return s[u];});
        update(out.trough,[](const State& s){return -s[u];});
        s=part.end;
        inspect(t+h,s,p);
        out.maxerr=max(out.maxerr,residual(s,p));
    };
    int last=int(p.T)+12000;
    for(int month=0;month<last;++month){
        fun.active=month<int(p.T);
        for(int k=0;k<per;++k){
            double t=month+double(k)/per;
            double end=month+double(k+1)/per;
            for(double z:dates) if(z>t && z<end){
                interval(t,z-t);
                t=z;
            }
            interval(t,end-t);
        }
        int stamp=month+1;
        out.excess.monthly=max(out.excess.monthly,total(s));
        out.cohort.monthly=max(out.cohort.monthly,focal(s));
        out.ordinary.monthly=max(out.ordinary.monthly,s[u]);
        if(history || stamp==60 || stamp==p.T || stamp==240) out.history[stamp]=s;
        if(stamp>=p.T && stamp>=through){
            out.tail=remainder(p,s);
            if(out.tail<tol){
                out.s=s;
                out.stop=stamp;
                return out;
            }
        }
    }
    throw std::runtime_error("tail not certified");
}

inline double distance(const Detail& h,const Detail& j){
    double r=0.;
    for(int idx:{WF,WE,WO,D0,D1,RR,E,G,AD,JD,ND,SV,HI,Vac,Direct,
                 Loss,Added,W03,W07,HD,Agents}) r=max(r,abs(h.s[idx]-j.s[idx]));
    return std::max({r,abs(h.excess.height-j.excess.height),
                     abs(h.cohort.height-j.cohort.height),abs(h.ordinary.height-j.ordinary.height),
                     abs(h.trough.height-j.trough.height),
                     abs(total(h.history.at(60))-total(j.history.at(60)))});
}

} // namespace
