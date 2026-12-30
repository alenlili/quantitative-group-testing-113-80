// Standalone transcript checker for graph.py. Column -> class direction.
// 4 limbs base 2^32 for exact nonnegative flows on 32-bit hosts.
#include <bits/stdc++.h>
using namespace std;
using U=uint64_t;
using D=uint32_t;
#ifdef NDEBUG
#error Assertions required
#endif
struct Wide {
    U h=0,l=0;
    Wide(U x=0):l(x){}
    Wide(U a,U b):h(a),l(b){}
    bool operator<(Wide b)const{return h!=b.h?h<b.h:l<b.l;}
    bool operator==(Wide b)const{return h==b.h&&l==b.l;}
    explicit operator bool()const{return h||l;}
    Wide operator+(Wide b)const{return Wide(h+b.h+U(l+b.l<l),l+b.l);}
    Wide operator-(Wide b)const{assert(!(*this<b));return Wide(h-b.h-U(l<b.l),l-b.l);}
};
template<class Z>Z prod(U a,U b){return a*b;}
template<> Wide prod<Wide>(U a,U b){
    if(!((a|b)>>32))return a*b;
    D x[2]={D(a),D(a>>32)},y[2]={D(b),D(b>>32)},z[4]={};
    for(int i=0;i<2;i++){
        U carry=0;
        for(int j=0;j<2;j++){
            U t=U(x[i])*y[j]+z[i+j]+carry;
            z[i+j]=D(t);carry=t>>32;
        }
        z[i+2]=D(carry);
    }
    return Wide((U(z[3])<<32)|z[2],(U(z[1])<<32)|z[0]);
}
template<class Z>struct Net{
    struct Link{int v,m;Z cap;};
    vector<vector<Link>> adj;
    vector<int> level,ptr,queue;
    int target;
    void reset(int t){
        target=t;if((int)adj.size()<=t)adj.resize(t+1);
        for(int i=0;i<=t;i++)adj[i].clear();
        level.resize(t+1);ptr.resize(t+1);queue.resize(t+1);
    }
    void join(int a,int b,Z w){
        if(!w)return;
        int i=adj[a].size(),j=adj[b].size();
        adj[a].push_back({b,j,w});adj[b].push_back({a,i,0});
    }
    Z advance(int u,Z x){
        if(u==target)return x;
        Z done=0;
        for(int&i=ptr[u];i<(int)adj[u].size();i++){
            auto &e=adj[u][i];
            if(!e.cap||level[e.v]!=level[u]+1)continue;
            Z r=advance(e.v,min(x,e.cap));
            e.cap=e.cap-r;
            auto&rev=adj[e.v][e.m];
            rev.cap=rev.cap+r;
            x=x-r;done=done+r;
            if(!x)break;
        }
        return done;
    }
    bool pass(Z need){
        while(need){
            fill(level.begin(),level.end(),-1);
            fill(ptr.begin(),ptr.end(),0);
            queue[0]=0;level[0]=0;int size=1;
            for(int i=0;i<size;i++){
                int a=queue[i];
                for(auto &e:adj[a])if(e.cap&&level[e.v]<0){
                    level[e.v]=1+level[a];queue[size++]=e.v;
                }
                if(level[target]>=0)break;
            }
            if(level[target]<0)return false;
            Z y=advance(0,need);assert(y);need=need-y;
        }
        for(auto&e:adj[target])assert(!adj[e.v][e.m].cap);
        return true;
    }
};
struct Col{int rank,g,mode;U w;};
struct Span{int a,b,s;};
struct Class{int code;bool left;};
struct Point{int l,r;vector<int> z,avail;};
template<class Z> struct Verify{
    Net<Z> net;
    vector<vector<Span>> spans;
    vector<Col> cols,used;
    vector<Class> types;
    vector<int> breaks;
    struct Chunk{vector<int> before,repeat;};
    vector<Chunk> chunks;
    map<int,vector<int>> memo;
    int d,g,head,n;
    U good=0,checks=0;
    const vector<int>&prefix(int r){
        auto it=memo.find(r);if(it!=memo.end())return it->second;
        int k=upper_bound(breaks.begin(),breaks.end(),r)-breaks.begin()-1;
        auto& p=chunks[k];
        vector<int> v=p.before;
        int rem=r-breaks[k],len=p.repeat.size();
        for(int i=0;i<len;i++)v[p.repeat[i]]+=rem/len+(i<rem%len);
        return memo.emplace(r,move(v)).first->second;
    }
    Point geom(int a,int b){
        auto &l=prefix(a);auto &r=prefix(b);
        Point p{a,b,{},{}};
        for(size_t i=0;i<l.size();++i)p.z.push_back(r[i]-l[i]);
        for(auto &c:used){
            auto &m=prefix(1<<c.rank);
            int v[3]={};
            for(int i=0;i<(int)m.size();i++){
                auto t=types[i];
                if(c.mode==1&&!t.left)assert(m[i]==l[i]);
                v[c.mode==2&&t.left?2:((t.code>>c.g)&1)]+=m[i]-l[i];
            }
            for(int x:v)p.avail.push_back(x);
        }
        return p;
    }
    bool run(const Point&p,const Point&q){
        ++checks;
        U l=p.r-p.l,r=q.r-q.l;
        int C=used.size(),M=types.size(),off=3*C+1;
        net.reset(off+M);
        Z need=0,total=0;
        static vector<U> scale;
        scale.resize(M);
        for(int k=0;k<M;k++){
            scale[k]=p.z[k]*r+q.z[k]*l;
            if(!scale[k])continue;
            Z demand=0;
            for(auto &u:used){
                U t=U(1)<<u.rank;
                demand=demand+prod<Z>(u.w,p.z[k]*(t-q.l)+q.z[k]*(t-p.l));
            }
            net.join(off+k,off+M,demand);
            total=total+demand;
        }
        for(int i=0;i<C;i++){
            Col c=used[i];
            for(int j=0;j<3;j++){
                int v=3*i+j;
                Z cap=prod<Z>(c.w,p.avail[v]*r+q.avail[v]*l);
                need=need+cap;net.join(0,v+1,cap);
            }
            for(int k=0;k<M;k++)if(scale[k]){
                auto a=types[k];
                if(c.mode==1&&!a.left)continue;
                int dest=c.mode==2&&a.left?2:((a.code>>c.g)&1);
                net.join(1+3*i+dest,off+k,prod<Z>(c.w,scale[k]));
            }
        }
        assert(need==total);
        return net.pass(need);
    }
    void box(Span x,Span y){
        if(!head&&!(x.a%2||y.a%2))return;
        vector<Point> v;
        for(int a:{x.a,x.b}){
            for(int b:{y.a,y.b}){
                v.push_back(geom(a,b));
                if(y.a==y.b)break;
            }
            if(x.a==x.b)break;
        }
        for(int i=0;i<(int)v.size();i++)for(int j=0;j<=i;j++)if(!run(v[i],v[j])){
            assert(i!=j);
            if((x.b-x.a)/x.s>(y.b-y.a)/y.s){
                int mid=x.a+((x.b-x.a)/x.s/2)*x.s;
                box({x.a,mid,x.s},y);box({mid+x.s,x.b,x.s},y);
            }else{
                int mid=y.a+((y.b-y.a)/y.s/2)*y.s;
                box(x,{y.a,mid,y.s});box(x,{mid+y.s,y.b,y.s});
            }
            return;
        }
    }
    void verify(int D,int G,int H,vector<Col> input,int nr){
        d=D;g=G;head=H;n=2<<d;cols=input;
        assert(g<25&&d<=27);
        int pos=0;
        spans.resize(d+1);
        map<pair<int,bool>,int> index;
        vector<int> tally;
        for(int j=0;j<nr;j++){
            int repeat,k;cin>>repeat>>k;
            vector<int> data;
            while(k--){
                int mask;cin>>mask;
                data.push_back(mask);data.push_back(mask^((1<<g)-1));
            }
            int end=pos+2*repeat,orig=pos;
            while(pos<end){
                int h=0;while(pos>=(2<<h))++h;
                int stop=min(end,2<<h);
                if(pos<head)stop=min(stop,head);
                int len=min(stop-pos,(int)data.size());
                breaks.push_back(pos);chunks.push_back({tally,{}});
                for(int i=pos;i<pos+len;i++){
                    int v=data[(i-orig)%data.size()];
                    pair<int,bool> key{v,i<head};
                    if(!index.count(key)){
                        index[key]=types.size();types.push_back({v,i<head});
                        tally.push_back(0);
                    }
                    int id=index[key];
                    chunks.back().repeat.push_back(id);
                    int last=i+(stop-1-i)/len*len;
                    tally[id]+=1+(last-i)/len;
                    spans[h].push_back({i,last,len});
                }
                pos=stop;
            }
        }
        assert(pos==n&&cin);
        for(auto&r:chunks)r.before.resize(types.size());
        for(int lo=1;lo<=d;lo++)for(int hi=lo;hi<=d;hi++){
            used.clear();
            for(auto c:cols)if(lo<=c.rank&&c.rank<=hi)used.push_back(c);
            for(auto x:spans[lo-1])for(auto y:spans[hi]){
                good+=U(1+(x.b-x.a)/x.s)*(1+(y.b-y.a)/y.s);
                box(x,{y.a+1,y.b+1,y.s});
            }
        }
        assert(good==(U(n)*n-4)/3);
    }
};
int main(){
    int d,g,h,c,r,num=0;U total=0,nets=0;
    while(cin>>d>>g>>h>>c>>r){
        vector<Col> v(c);
        U w=0;
        for(auto&u:v){cin>>u.rank>>u.g>>u.w>>u.mode;w+=u.w;}
        assert(w<(U(1)<<59));
        U n=2<<d;
        if(w<=numeric_limits<U>::max()/n/n/2){
            Verify<U> solver;solver.verify(d,g,h,v,r);total+=solver.good;nets+=solver.checks;
        }else{
            Verify<Wide> solver;solver.verify(d,g,h,v,r);total+=solver.good;nets+=solver.checks;
        }
        ++num;
        if(num%10==0||num==143)cout<<num<<" cases, intervals "<<total<<" networks "<<nets<<endl;
    }
    assert(num==453);
    cout<<"PASS "<<num<<" cases, intervals "<<total<<" networks "<<nets<<endl;
}
