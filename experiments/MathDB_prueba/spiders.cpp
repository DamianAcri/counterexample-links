// Exhaustive computation of equidistant dimension, independent of path/AP formulas.
// C++17, GNU/Clang intrinsics. No external graph or solver library required.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <queue>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Mask=uint64_t;
Mask bit(int i){return Mask(1)<<i;}
int pop(Mask m){return __builtin_popcountll(m);}
int low(Mask m){return __builtin_ctzll(m);}
using Dist=vector<vector<int>>;

// Arms are positive edge lengths with a single common center.
Dist distances(int a,int b,int c){
    int n = 1+a+b+c;
    vector<vector<int>> g(n);
    int qv=0;
    for(int arm:{a,b,c}){
        int p=0;
        for(int i=1;i<=arm;i++){
            int u=++qv;
            g[p].push_back(u); g[u].push_back(p); p=u;
        }
    }
    Dist d(n,vector<int>(n,-1));
    for(int v=0;v<n;v++){
        queue<int> q; q.push(v); d[v][v]=0;
        while(!q.empty()){
            int u=q.front(); q.pop();
            for(int w:g[u]) if(d[v][w]<0){
                d[v][w]=d[v][u]+1; q.push(w);
            }
        }
        for(int z:d[v]) if(z<0) throw logic_error("disconnected graph");
    }
    return d;
}
// A pair of unobserved vertices is impossible if all equidistant witnesses
// are unobserved as well. The graph generates all such forbidden sets from BFS.
struct Search {
    Mask ban2[64]={}, ban3[64][64]={};
    Mask witness=0;
    int best=0;
    void forbid(Mask f){
        if(pop(f)<2 || pop(f)>3) throw logic_error("unsupported forbidden set size");
        for(Mask a=f;a;a&=a-1){
            int i=low(a); Mask rest=f^bit(i);
            if(pop(rest)==1) ban2[i]|=rest;
            else for(Mask b=rest;b;b&=b-1) ban3[i][low(b)]|=rest^bit(low(b));
        }
    }
    void visit(Mask chosen,Mask candidates,int size){
        if(size>best){best=size; witness=chosen;}
        while(size+pop(candidates)>best){
            int i=low(candidates); candidates&=candidates-1;
            Mask next=candidates & ~ban2[i];
            for(Mask a=chosen;a;a&=a-1) next &= ~ban3[i][low(a)];
            visit(chosen|bit(i),next,size+1);
        }
    }
};
bool valid(const Dist& d,const vector<int>& U){
    for(int i:U) for(int j:U) if(i<j){
        bool ok=false;
        for(int w=0;w<(int)d.size();w++) if(d[i][w]==d[j][w] &&
             find(U.begin(),U.end(),w)==U.end()){ok=true;break;}
        if(!ok) return false;
    }
    return true;
}
vector<int> solve(const Dist& d){
    int n=d.size(); vector<int> answer;
    // Check directly that two vertices at opposite parities from 0
    // have no witness. Hence the unobserved set U uses just one class.
    for(int i=0;i<n;i++) for(int j=0;j<i;j++)
        if((d[0][i]^d[0][j])&1) for(int w=0;w<n;w++)
            if(d[i][w]==d[j][w]) throw logic_error("invalid parity reduction");
    for(int c=0;c<=1;c++){
        vector<int> v;
        for(int i=0;i<n;i++) if(d[0][i]%2==c) v.push_back(i);
        int m=v.size(); if(m>63) throw logic_error("too many vertices in class");
        Search s;
        for(int a=0;a<m;a++) for(int b=0;b<a;b++){
            Mask f=bit(a)|bit(b);
            bool already=false;
            for(int w=0;w<n;w++) if(d[v[a]][w]==d[v[b]][w]){
                if(d[0][w]%2!=c){already=true;break;} // always observed
                int t=find(v.begin(),v.end(),w)-v.begin(); f|=bit(t);
            }
            if(!already) s.forbid(f);
        }
        s.visit(0,bit(m)-1,0);
        if(s.best>(int)answer.size()){
            answer.clear();
            for(int a=0;a<m;a++) if(s.witness&bit(a)) answer.push_back(v[a]);
        }
    }
    if(!valid(d,answer)) throw logic_error("invalid witness");
    // Literal subset enumeration on small graphs without ANY parity shortcut.
    if(n<=10){
        for(Mask u=0;u<bit(n);u++) if(pop(u)>(int)answer.size()){
            vector<int> trial;
            for(int i=0;i<n;i++) if(u&bit(i)) trial.push_back(i);
            if(valid(d,trial)) throw logic_error("better witness found");
        }
    }
    return answer;
}

#ifndef SKIP_DRIVER
int main(){
    cout<<"n,a,b,c,eqdim,path,gap,U\n";
    for(int n=4;n<=81;n++){
        int path=n-int(solve(distances(n-1,0,0)).size());
        for(int a=1;3*a<=n-1;a++) for(int b=a;a+2*b<=n-1;b++){
            int c=n-1-a-b;
            auto u=solve(distances(a,b,c));
            int t=n-int(u.size());
            cout<<n<<","<<a<<","<<b<<","<<c<<","<<t<<","<<path<<","<<t-path<<",";
            for(int x:u)cout<<x<<" ";
            cout<<"\n";
        }
    }
}
#endif
