// Optional detailed reconstruction. Exchange local arrays with detailed.py.
// No external dependencies. Inputs are verified against the data hashes.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <vector>

constexpr int N=4050;
using Integers=std::array<std::int64_t,N>;
using Prices=std::array<double,N>;

struct Pair { int j; double a; };
using Matrix=std::vector<std::vector<Pair>>;
template<class T> void get(T& value) {
    if(std::fread(&value,1,sizeof(value),stdin)!=sizeof(value))
        throw std::runtime_error("short input");
}
template<class T> void send(const T& value) {
    if(std::fwrite(&value,1,sizeof(value),stdout)!=sizeof(value))
        throw std::runtime_error("short output");
}

Prices dual(const Matrix& mat,const Prices& x) {
    Prices result{};
    for(int i=0;i<N;++i)
        for(const auto& [j,a]:mat[i])
            result[j]+=a*x[i];
    return result;
}

template<int K> int solve(const Matrix& mat) {
    using Quantities=std::array<std::array<double,K>,N>;
    static_assert(sizeof(Quantities)==N*K*8);
    Quantities demand{},x{};
    get(demand);
    int steps=0;
    double err=0.;
    while(++steps<=500) {
        Quantities y=demand;
        for(int i=0;i<N;++i) {
            auto& line=y[i];
            for(const auto& [j,a]:mat[i]) {
                for(int k=0;k<K;++k)
                    line[k]+=a*x[j][k];
            }
        }
        std::array<double,K> residual{};
        for(int i=0;i<N;++i)
            for(int k=0;k<K;++k)
                residual[k]+=std::abs(y[i][k]-x[i][k]);
        err=*std::max_element(residual.begin(),residual.end());
        if(err<1e-14) break;
        x=y;
    }
    if(steps>500) return 5;
    send(std::array<double,2>{double(steps),err});
    send(x);
    std::fflush(stdout);
    return 0;
}

int main() {
    static_assert(sizeof(std::int64_t)==8 && sizeof(double)==8);
    Integers X{},row{};
    Prices cut{};
    Matrix mat(N);
    get(X);
    get(cut);
    for(int i=0;i<N;++i) {
        get(row);
        auto size=std::count_if(row.begin(),row.end(),[](auto v){return v!=0;});
        mat[i].reserve(size);
        for(int j=0;j<N;++j) {
            if(row[j]==0) continue;
            if(row[j]<0 || X[i]<=0 || X[j]<=0) return 2;
            mat[i].push_back({j,double(row[j])/X[j]});
        }
    }
    // Columns can sum to more than one in individual industries. Check
    // contraction of a power in the induced 1-norm without forming A^k.
    Prices v{};
    v.fill(1.);
    double norm=0,first=0;
    int power=0;
    while(power<100) {
        v=dual(mat,v);
        norm=*std::max_element(v.begin(),v.end());
        if(++power==1) first=norm;
        if(norm<.95) break;
    }
    if(!(norm<.95)) return 3;
    Prices adjustment{};
    int price_steps=0;
    double err=0.;
    while(++price_steps<=500) {
        auto y=dual(mat,adjustment);
        err=0.;
        for(int i=0;i<N;++i) {
            y[i]+=cut[i];
            err=std::max(err,std::abs(y[i]-adjustment[i]));
        }
        if(err<1e-15) break;
        adjustment=y;
    }
    if(price_steps>500) return 4;
    send(std::array<double,5>{first,double(power),norm,double(price_steps),err});
    send(adjustment);
    std::fflush(stdout);
    if(solve<7>(mat)) return 5;
    if(solve<3>(mat)) return 6;
    return 0;
}
