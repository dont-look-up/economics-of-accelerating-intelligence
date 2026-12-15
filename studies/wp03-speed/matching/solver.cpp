// Run a finite ordered batch of scenarios. Keep input and failure identifiers.
#include "advance.h"
#include <fstream>

using namespace searchmodel;
int main(int argc,char**argv){
    if(argc!=2) return 2;
    std::ofstream monthly(argv[1]);
    if(!monthly.good())return 3;
    monthly<<std::setprecision(16)
           <<"case,month,fresh,impaired,placed,entrant_fresh,entrant_impaired,entrant_placed,"
           <<"ordinary_change,lagged_capacity_change,incumbent_months,entrant_months,ordinary_months,"
           <<"first,diverted,repeats,W03,W07,exit_outside,expansion\n";
    std::cout<<std::setprecision(16)
       <<"case,status,steps,T,first,diverted,repeats,missing,expansion,W,incumbent,entrant,ordinary,"
       <<"effort,scale,alternative,new_tasks,match_bonus,dispersion,extra_hires,capacity,"
       <<"W03,W07,inc03,inc07,foc03,foc07,impaired_hires,peak,peak_t,Xpeak,Xpeak_t,"
       <<"Bpeak,Bpeak_t,Bmin,Bmin_t,monthly_peak,monthly_X,monthly_B,Uend,Xend,Bend,U60,X60,B60,"
       <<"tail_end,tail_bound,identity\n";
    std::string id;
    int per,save,tech,flag;
    Params p;
    while(std::cin>>id>>per>>save>>p.T>>p.D>>p.B>>p.h>>p.w>>p.k>>p.z>>p.r>>
          p.beta>>p.tau>>p.rho>>p.eta>>p.q>>flag>>p.common>>tech>>p.epsilon>>p.n>>p.share){
        p.convex=flag==1;
        p.heads=flag==2;
        p.step=flag==3;
        p.technical=tech==1;
        try{
            Detail run=simulate(p,per,save!=0,1e-11,save?300:60);
            auto& s=run.s;
            std::cout<<id<<",ok,"<<per<<','<<p.T;
            for(int i:{D0,D1,RR,Loss,Added,Direct,WF,WE,WO,E,G,AD,JD,ND,SV,HI,Vac,W03,W07,C03,C07,X03,X07,Agents})
                std::cout<<','<<s[i];
            for(auto pk:{run.excess,run.cohort,run.ordinary,run.trough})
                std::cout<<','<<pk.height<<','<<pk.when;
            for(auto pk:{run.excess,run.cohort,run.ordinary}) std::cout<<','<<pk.monthly;
            for(int t:{int(p.T),60}){
                const auto& r=run.history.at(t);
                std::cout<<','<<total(r)<<','<<focal(r)<<','<<r[u];
            }
            std::cout<<','<<run.stop<<','<<run.tail<<','<<run.maxerr<<'\n';
            if(save) for(const auto& entry:run.history){
                if(entry.first>300) break;
                monthly<<id<<','<<entry.first;
                for(int i:{f0,a0,searchmodel::y0,f1,a1,searchmodel::y1,u,v,WF,WE,WO,D0,D1,RR,W03,W07,Loss,Added})
                    monthly<<','<<entry.second[i];
                monthly<<'\n';
            }
        }catch(const std::exception& exc){
            std::cout<<id<<",failed,"<<per<<','<<p.T;
            for(int i=0;i<43;++i)std::cout<<',';
            std::cout<<'\n';
            std::cerr<<id<<' '<<exc.what()<<'\n';
        }
    }
    return std::cin.eof()?0:4;
}
