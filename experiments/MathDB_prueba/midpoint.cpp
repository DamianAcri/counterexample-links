// Second check for the claimed failures. No graph library or shared search code.
// Input lines on stdin: a b c target. Arms sorted by length. Check whether
// each color contains a permitted subset of size target.
#include <iostream>
#include <algorithm>
#include <cstdint>
#include <vector>
#include <stdexcept>
using namespace std;
struct Point{int arm,r;};
int distance_on_tree(Point u,Point v){
    return u.arm==v.arm ? abs(u.r-v.r) : u.r+v.r;
}
using Bits=uint64_t;
struct Test {
    Bits endset[60][60]={};
    int used[60]={};
    bool exists(Bits free,int level,int need){
        if(need==1)return free!=0;
        while(__builtin_popcountll(free)>=need){
            int x=__builtin_ctzll(free);free^=Bits(1)<<x;
            Bits illegal=0;
            for(int j=0;j<level;j++)illegal|=endset[used[j]][x];
            used[level]=x;
            if(exists(free & ~illegal,level+1,need-1))return true;
        }
        return false;
    }
    bool check(int a,int b,int c,int color,int target){
        vector<Point> v;
        if(!color)v.push_back({-1,0});
        int arm[3]={a,b,c};
        for(int r=2-color;r<=c;r+=2)for(int j=0;j<3;j++)
            if(arm[j]>=r)v.push_back({j,r});
        int n=v.size();
        if(n>60 || target<1)throw logic_error("unsupported");
        // By depth order the last point cannot be an interior midpoint.
        // A noncentral midpoint is the only possible witness for the two
        // endpoints. At the center there is always a free arm as a witness.
        for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)
          for(int k=j+1;k<n;k++){
            int u=distance_on_tree(v[i],v[j]);
            int h=distance_on_tree(v[i],v[k]);
            int w=distance_on_tree(v[j],v[k]);
            if((v[i].r && u==h && w==2*u) ||
               (v[j].r && u==w && h==2*u))
                 endset[i][j]|=Bits(1)<<k;
          }
        return exists((Bits(1)<<n)-1,0,target);
    }
};
int main(){
    int a,b,c,target;
    cout<<"a,b,c,target,possible_even,possible_odd\n";
    while(cin>>a>>b>>c>>target){
        bool e=Test().check(a,b,c,0,target),o=Test().check(a,b,c,1,target);
        cout<<a<<","<<b<<","<<c<<","<<target<<","<<e<<","<<o<<"\n";
    }
}
