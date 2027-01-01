#include "network.h"
#include <numeric>
Network net;
int g,t,code[64];
I cases=0,flows=0,leaves=0,negative=0;
vector<V> data;
bool flow(int a,int b,const V& w,I z,I spare=0){
    // Spare mass is placed canonically on the left.
    int l=b-a,r=t-a,base=l+1;
    I W=accumulate(w.begin(),w.begin()+g,I(0));
    net.clear(l+2*g+2);
    for(int x=a;x<b;++x){
        I val=r*(W+spare)-l*spare*(x<t)+z*((24-a)-l*(x<24));
        if(val<0){++negative;return false;}
        net.add(0,x-a+1,val);
    }
    for(int j=0;j<g;++j){
        int m=0;
        for(int x=a;x<(j<g-3?b:min(24,b));++x){
            int v=code[x]>>j&1;
            net.add(x-a+1,base+2*j+v,w[j]*l);
            if(x<t)m+=v;
        }
        net.add(base+2*j,net.n-1,w[j]*(r-m)*l);
        net.add(base+2*j+1,net.n-1,w[j]*m*l);
    }
    ++flows;
    return net.full(r*W*l);
}
constexpr I scale=100000;
struct Box{
    V v; I rest,z;
    Box(int x,int y):v(g,scale),rest(0),z(0){
        if(x+1==y){v=data[x];z=v.back();return;}
        for(int i=x;i<y;i++){
            const V &u=data[i];
            I s=accumulate(u.begin(),u.begin()+g,I(0));
            for(int j=0;j<g;j++)v[j]=min(v[j],scale*u[j]/s);
            z=max(z,(scale*u[g]+s-1)/s);
        }
        rest=scale-accumulate(v.begin(),v.end(),I(0));
    }
    bool check(int a,int b){
        I need=(t==16 && b>24 && a<8?z:0);
        if(!rest)return flow(a,b,v,need);
        if(flow(a,b,v,need,rest))return true;
        for(int j=0;j<g;++j){
            v[j]+=rest;
            bool good=flow(a,b,v,need);
            v[j]-=rest;
            if(!good)return false;
        }
        return true;
    }
};
using P=pair<int,int>;
void prove(int x,int y,const vector<P>& arcs){
    if(arcs.empty())return;
    Box B(x,y);vector<P> fail;
    for(auto p:arcs){
        if(!B.check(p.first,p.second))fail.push_back(p);
        else leaves++;
    }
    if(!fail.empty()){
        if(x+1==y){
            cout<<"FAIL t "<<t<<" item "<<x<<" arc "<<fail[0].first<<" "<<fail[0].second<<endl;
            exit(2);
        }
        int mid=(x+y)/2;
        prove(x,mid,fail);prove(mid,y,fail);
    }
}
int main(){
    int n,blocks=0;
    while(cin>>t>>g>>n){
        if(g<6||g>7||t<2||t>16||n<1)return 3;
        for(int &v:code)if(!(cin>>v))return 3;
        data.assign(n,V(g+1));
        for(auto& w:data)for(auto& v:w)if(!(cin>>v)||v<0||v>2000000000000LL)return 3;
        vector<P> req;
        for(int a=0;a<t;a++)for(int b=t+1;b<=(t==16?64:24);b++)req.emplace_back(a,b);
        cases+=n*req.size();
        cout<<"block "<<++blocks<<" t "<<t<<" vectors "<<n<<endl;
        prove(0,n,req);
    }
    cout<<"low blocks "<<blocks<<" arcs "<<cases<<" boxes passed "<<leaves<<" negative "<<negative<<" flows "<<flows<<endl;
}
