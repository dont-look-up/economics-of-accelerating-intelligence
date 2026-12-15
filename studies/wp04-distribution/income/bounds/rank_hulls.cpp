// Independent threshold verifier. Build with c++ -O3 -std=c++17 rank_hulls.cpp -o rank_hulls
// No code or numerical output from the paper is read by this program.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <utility>
#include <vector>
using Mask=std::uint64_t;
using Point=std::pair<int,int>;
struct Rat { int num,den; };
bool less_than(Rat x,Rat y){ return x.num*y.den < y.num*x.den; }

// Exists t in [0,1] with all three affine expressions STRICTLY positive?
// Express each as  p + (q-p)t > 0. Endpoint-only positivity is impossible
// by continuity, so a strict lower bound below a strict upper bound suffices.
bool crosses(Point left,Point right,int k,int n){
    Rat lo{0,1},hi{1,1};
    auto cut=[&](int p,int q){
        if(p==q)return p>0;
        if(p<q){
            Rat b{-p,q-p};
            if(less_than(lo,b))lo=b;
        }else{
            Rat b{p,p-q};
            if(less_than(b,hi))hi=b;
        }
        return less_than(lo,hi);
    };
    auto [a,b]=left;
    auto [c,d]=right;
    return cut(a-k+1,c-k+1) && cut(b-n+k,d-n+k) && cut(a+b-n,c+d-n);
}

struct Result { std::uint32_t feasible; };
struct Audit {
    int n, side, block, stride;
    std::array<std::array<Mask,128>,8> dp{};
    std::array<std::vector<std::pair<int,int>>,8> incoming;
    std::array<std::array<int,7>,64> bits{};
    std::unordered_map<Mask,std::array<long long,2>> histogram;
    std::array<long long,8> feasible{},both{};
    long long rows=0,ordered=0;

    explicit Audit(int size):n(size),side(n+1),block(side*side),stride(n+1){
        if(n>7 || n<1)throw std::invalid_argument("supported sizes 1 through 7");
        for(int s=1;s<(1<<n);++s) {
            int d=0;
            for(int j=0;j<n;++j)d+=bool(s&(1<<j));
            for(int j=0;j<n;++j)if(s&(1<<j))incoming[d].push_back({s,j});
        }
        for(int r=0;r<block;++r)for(int j=0;j<n;++j)
            bits[r][j]=(j<r/side ? stride:0)+(j>=r%side ? 1:0);
        dp[0][0]=1;
    }

    void visit(int depth,int start,bool monotone){
        for(int row=start;row<block;++row){
            const bool both_orders=monotone && (depth==0 || start%side<=row%side);
            const auto &prev=dp[depth];
            if(depth==n-1){
                int full=(1<<n)-1;
                Mask points=0;
                for(int j=0;j<n;++j)points|=prev[full^(1<<j)]<<bits[row][j];
                auto &bucket=histogram[points];
                bucket[0]++;
                bucket[1]+=both_orders;
            }else{
                auto &now=dp[depth+1];
                now.fill(0);
                for(auto [s,j]:incoming[depth+1])now[s]|=prev[s^(1<<j)]<<bits[row][j];
                visit(depth+1,row,both_orders);
            }
        }
    }

    Result classify(Mask support){
        int ma=0,mb=0,ms=0;
        std::vector<Point> points;
        for(int a=0;a<=n;++a)for(int b=0;b<=n;++b){
            if(!(support&(Mask(1)<<(a*stride+b))))continue;
            points.push_back({a,b});
            ma=std::max(ma,a); mb=std::max(mb,b); ms=std::max(ms,a+b);
        }
        if(points.empty())throw std::logic_error("no perfect assignment");
        // Separate, stronger check of the integer threshold criterion for ALL target pairs.
        auto attainable=[&](int x,int y){
            for(auto [a,b]:points)if(a>=x && b>=y)return true;
            return false;
        };
        for(int x=0;x<=n;++x)for(int y=0;y<=n;++y)
            if((ma>=x && mb>=y && ms>=x+y)!=attainable(x,y))
                throw std::logic_error("two-target criterion failed");
        std::uint32_t f=0;
        for(int k=1;k<=n;++k){
            bool pure=attainable(k,n+1-k);
            // Test existence of SOME fractional-only threshold in (k-1,k].
            // Any feasible point can be pushed northeast to an edge of the hull.
            bool fractional=false;
            for(int i=0;i<(int)points.size() && !fractional;++i)
                for(int j=i;j<(int)points.size();++j)
                    if(crosses(points[i],points[j],k,n)){ fractional=true; break; }
            if(pure!=fractional)throw std::logic_error("fractional-only quantile found");
            if(pure)f|=(std::uint32_t(1)<<k);
        }
        return {f};
    }

    void run(){
        visit(0,0,true);
        for(const auto &entry:histogram){
            const auto &count=entry.second;
            Result result=classify(entry.first);
            rows+=count[0]; ordered+=count[1];
            for(int k=1;k<=n;++k)if((result.feasible>>k)&1){
                feasible[k]+=count[0];
                both[k]+=count[1];
            }
        }
        auto choose=[](long long a,int b){
            long long c=1;
            for(int i=1;i<=b;++i)c=c*(a-i+1)/i;
            return c;
        };
        if(rows!=choose(block+n-1,n)||ordered!=choose(2*n,n)*choose(2*n,n))
            throw std::logic_error("multiset count");
        for(int k=1;k<=n;++k)
            std::cout <<n<<","<<k<<","<<rows<<","<<histogram.size()<<","<<feasible[k]
                      <<","<<ordered<<","<<both[k]<<","<<ordered-both[k]<<",0,0\n";
    }
};
int main(){
    std::cout<<"n,k,row_multisets,count_supports,one_axis_feasible,two_axis_cases,"
                "two_axis_feasible,two_axis_infeasible,quantile_failures,integer_failures\n";
    for(int n=1;n<=7;++n)Audit(n).run();
}
