// Independent deterministic numerical check, C++17 standard library
#include <cstdlib>
#include <iostream>
#include <iomanip>
#include <vector>
#include <cmath>
#include <algorithm>
#include <stdexcept>
using namespace std;
constexpr double beta=.04,Z=.02625,I=.35,a0=.1,chi=.293,gamma0=43.78,lambda0=59.11;
constexpr double s[]={.3777,.4138,.2085}, w[]={.7102,1.1440,.9787},
    pv[]={19.7497,14.6844,5.8586}, hr[]={1.371473,1.266131,1.068394};
double relax=.35;
double H0=0,rho0=0,wage=0;
double mu(double v){return chi/(1+exp(lambda0*v-gamma0));}
double option(double v){return chi/lambda0*log1p(exp(gamma0-lambda0*v));}
struct Report {double cd,cu,b,share;};
struct Flow {
    double u=0,r=0,d=0;
    Flow operator+(Flow o)const{return {u+o.u,r+o.r,d+o.d};}
    Flow operator*(double k)const{return {k*u,k*r,k*d};}
};
double ann(double x){return -expm1(-beta*x)/beta;}
double first(double x){return (ann(x)-x*exp(-beta*x))/beta;}
Report run(int scale,int horizon,double k,double start,double H,double rho){
    const int N=horizon*scale, n=100*scale;
    const double h=1./scale;
    vector<Flow> y(N+1);
    vector<double> v(N+1,start),c(N+1),j(N+1),wN(N+1),f(N+1);
    auto adoption=[&](double t){return 1/(1+9*exp(-k*t));};
    auto flow=[&](double t){double z=9*exp(-k*t);return I*k*z/((1+z)*(1+z));};
    auto completion=[&](double u){return -Z*expm1(-rho*u/Z);};
    auto rhs=[&](double t,Flow state,double val){
        double m=completion(state.u),d=mu(val)*state.u;
        return Flow{flow(t)-m-d,m,d};
    };
    // RHS with clock running backwards.
    auto back=[&](double val,double u,double income){
        double r=(u>0?completion(u)/u:rho);
        return r*(income/H-val)+option(val)-beta*val;
    };
    double defect=0;
    int it=0;
    for(;;){
        for(int i=0;i<N;i++){
            double t=i*h,mid=(v[i]+v[i+1])/2;
            auto p=rhs(t,y[i],v[i]);
            auto q=rhs(t+h/2,y[i]+p*(h/2),mid);
            auto r=rhs(t+h/2,y[i]+q*(h/2),mid);
            auto z=rhs(t+h,y[i]+r*h,v[i+1]);
            y[i+1]=y[i]+(p+(q+r)*2+z)*(h/6);
        }
        // f(t) = present value through infinity of piecewise-linear wN.
        for(int i=0;i<=N;i++)wN[i]=pow(1+y[i].r/(1-I),-1/1.5);
        f[N]=wN[N]/beta;
        const double midweight=first(h)/h,discount=exp(-beta*h),left=ann(h)-midweight;
        for(int i=N-1;i>=0;i--)
            f[i]=left*wN[i]+midweight*wN[i+1]+discount*f[i+1];
        fill(j.begin(),j.end(),0.);
        for(int g=0;g<3;g++){
            double T=-log1p(-beta*pv[g])/beta;
            int m=int(T/h);
            double b=h-(T-m*h),x=first(b)/b,q=exp(-beta*b);
            double a=1-beta*pv[g];
            for(int i=0;i<=N;i++){
                double tail=f[N];
                if(i+m<N){
                    int l=i+m;
                    double val=wN[l+1]+(wN[l]-wN[l+1])*b/h;
                    tail=(ann(b)-x)*val+x*wN[l+1]+q*f[l+1];
                }
                j[i]+=s[g]*w[g]*(f[i]-a*tail);
            }
        }
        double lo=0,hi=2;
        for(int z=0;z<60;z++){
            double m=(lo+hi)/2;
            if(back(m,0,j[N])>0)lo=m;
            else hi=m;
        }
        c[N]=(lo+hi)/2;
        for(int i=N;i>0;i--){
            double um=(y[i].u+y[i-1].u)/2,jm=(j[i]+j[i-1])/2;
            double p=back(c[i],y[i].u,j[i]);
            double q=back(c[i]+h*p/2,um,jm);
            double r=back(c[i]+h*q/2,um,jm);
            double z=back(c[i]+h*r,y[i-1].u,j[i-1]);
            c[i-1]=c[i]+h*(p+2*q+2*r+z)/6;
        }
        defect=0;
        for(int i=0;i<=N;i++){
            if(!isfinite(c[i]))throw runtime_error("invalid value");
            defect=max(defect,abs(c[i]-v[i]));
        }
        ++it;
        if(defect<=1e-11)break;
        if(it>=300){cerr<<"iteration failure k="<<k<<" defect="<<defect<<"\n";exit(1);}
        for(int i=0;i<=N;i++)v[i]+=relax*(c[i]-v[i]);
    }
    double mass=0,bell=0,stock=0,cd=0,cu=0,benef=0,wt=0,slope=0;
    for(int i=0;i<=N;i++){
        Flow a=y[i];
        if(min({a.u,a.r,a.d}) < -1e-12)throw runtime_error("negative");
        mass=max(mass,abs(a.u+a.r+a.d-I*(adoption(i*h)-a0)));
        if(i>n)continue;
        if(i>0 && i<n){
            bell=max(bell,abs((v[i+1]-v[i-1])/(2*h)+back(v[i],a.u,j[i])));
            Flow err=(y[i+1]+y[i-1]*(-1))*(.5/h)+rhs(i*h,a,v[i])*(-1);
            stock=max({stock,abs(err.u),abs(err.r),abs(err.d)});
        }
        double z=(i==0||i==n?1:i%2?4:2)*h/3,t=i*h,ex=mu(v[i]),disc=z*exp(-beta*t);
        cd+=disc*j[i]*ex*a.u;
        cu+=disc*wage*wN[i]*a.u;
        benef+=disc*flow(t)/(beta*.6*I*(1-a0));
        wt+=z*a.u;
        slope+=z*a.u*lambda0*ex*(1-ex/chi);
    }
    if(mass>1e-8)throw runtime_error("mass");
    double share=y[n].d/(I*(1-a0));
    cout<<scale<<" "<<horizon<<" "<<k<<" "<<start<<" "<<H<<" "<<rho<<" "<<it<<" "<<defect<<" "<<mass<<" "<<bell<<" "<<stock<<" "<<share<<" "<<slope/wt<<" "<<cd<<" "<<cu<<" "<<benef<<"\n";
    return {cd,cu,benef,share};
}
void paircheck(int scale,int horizon,double start,double H,double rho){
    auto a=run(scale,horizon,.30,start,H,rho);
    auto b=run(scale,horizon,1,start,H,rho);
    double d=(b.cd-a.cd)/(b.b-a.b),u=(b.cu-a.cu)/(b.b-a.b);
    cout<<"components_D_U_gY_gW "<<d<<" "<<u<<" "<<d+u<<" "<<.42*d+u<<"\n";
}
int main(int argc, char**){
    if(argc>1)relax=1;
    for(int g=0;g<3;g++){
        H0+=s[g]*w[g]*pv[g];rho0+=s[g]*hr[g];wage+=s[g]*w[g];
    }
    cout<<setprecision(12)<<"steps_per_year horizon speed start H rho it update mass bell stock share slope CD CU B\n";
    for(int n:{20,40,80})paircheck(n,120,.8,H0,rho0);
    paircheck(80,120,.4,H0,rho0);
    paircheck(80,160,.8,H0,rho0);
    for(double r:{1.265,1.26})paircheck(80,120,.8,13.44,r);
}
