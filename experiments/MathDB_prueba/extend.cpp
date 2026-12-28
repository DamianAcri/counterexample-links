// Compute the signs on larger sizes. Only the n=81 base rows are used.
// Failures require exhaustive search. Every pass is accompanied by a witness.
#define SKIP_DRIVER
#include "spiders.cpp"

#include <map>
#include <fstream>
#include <sstream>
using Key=array<int,3>;
struct Record{bool fails;vector<int> u;};
int main(){
    ifstream f("spiders.csv");
    map<Key,Record> prev;
    string s;
    while(getline(f,s)){
        replace(s.begin(),s.end(),',',' ');
        istringstream in(s);
        int n,e,p,g;Key k;
        if(!(in>>n>>k[0]>>k[1]>>k[2]>>e>>p>>g) || n!=81) continue;
        int x;vector<int> u;
        while(in>>x)u.push_back(x);
        if(p!=65 || int(u.size())!=n-e || g!=e-p)throw logic_error("base");
        prev[k]={g>0,u};
    }
    if(prev.size()!=533)throw logic_error("missing base rows");
    cout<<"n,a,b,c,q_path,violates,source,shortened_arm,U\n";
    auto oldpath=solve(distances(80,0,0));
    for(int n=82;n<=100;n++){
        map<Key,Record> now;
        auto path=solve(distances(n-1,0,0));
        int q=path.size();
        if(q!=16)throw logic_error("outside plateau");
        cout<<n<<",0,0,"<<n-1<<","<<q<<",0,path,,";
        for(int x:path)cout<<x<<" ";
        cout<<"\n";
        int direct=0,fail=0;
        for(int a=1;3*a<=n-1;a++) for(int b=a;a+2*b<=n-1;b++){
            int c=n-1-a-b; Key k{a,b,c}; vector<int> u;
            int arm=-1;
            for(int i=0;i<3;i++){
                if(i && k[i]==k[i-1])continue;
                Key sub=k;sub[i]--;
                int offset=1;
                for(int j=0;j<=i;j++)offset+=sub[j];
                if(sub[0]==0){ // the path obtained by dropping length-one arm
                    for(int pos:oldpath){
                        int t=pos<=b ? b-pos : pos;
                        u.push_back(t+(t>=offset));
                    }
                }else if(!prev.at(sub).fails){
                    for(int t:prev.at(sub).u)u.push_back(t+(t>=offset));
                }
                if(!u.empty()){
                    arm=i;
                    if(int(u.size())<q)throw logic_error("insufficient inherited set");
                    break;
                }
            }
            if(arm<0){direct++;u=solve(distances(a,b,c));}
            bool bad=int(u.size())<q;
            if(bad)fail++;
            if(!valid(distances(a,b,c),u)) throw logic_error("infeasible");
            now[k]={bad,u};
            cout<<n<<","<<a<<","<<b<<","<<c<<","<<q<<","<<bad<<","<<(arm<0?"direct":"inherited")<<","<<arm<<",";
            for(int x:u)cout<<x<<" ";
            cout<<"\n";
        }
        cerr<<n<<": "<<now.size()<<" shapes, "<<direct<<" evaluated, "<<fail<<" violations\n";
        prev=move(now); oldpath=path;
    }
}
