// F5, C++14, exact block-flow oracle. See Section 6.1 and Appendix C.
// Nonnegative 128-bit capacities also work with 32-bit MinGW.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <tuple>
#include <vector>
using namespace std;
using U=uint64_t;
struct Z {
    U hi,lo;
    Z(U v=0):hi(0),lo(v){}
    Z(U h,U l):hi(h),lo(l){}
    explicit operator bool() const {return hi||lo;}
    bool operator<(Z b)const {return hi<b.hi||(hi==b.hi&&lo<b.lo);}
    bool operator==(Z b)const {return hi==b.hi&&lo==b.lo;}
    Z operator+(Z b)const {return Z(hi+b.hi+(lo+b.lo<lo),lo+b.lo);}
    Z operator-(Z b)const {assert(!(*this<b));return Z(hi-b.hi-(lo<b.lo),lo-b.lo);}
};
Z mul(U a,U b){
    const U M=0xffffffffULL;
    if(((a|b)>>32)==0) return Z(a*b);
    U p=(a&M)*(b&M),q=(a&M)*(b>>32),r=(a>>32)*(b&M),s=(a>>32)*(b>>32);
    U mid=(p>>32)+(q&M)+(r&M);
    return Z(s+(q>>32)+(r>>32)+(mid>>32),(mid<<32)|(p&M));
}
struct Flow {
    struct Edge{int v,next;Z cap;};
    vector<Edge> edges;
    vector<int> head,it,dist,q;
    void init(int n) {
        edges.clear();head.assign(n,-1);it.resize(n);dist.resize(n);q.resize(n);
    }
    void add(int u,int v,Z c) {
        if(!c)return;
        edges.push_back({v,head[u],c});head[u]=int(edges.size())-1;
        edges.push_back({u,head[v],Z()});head[v]=int(edges.size())-1;
    }
    bool bfs(int s,int t){
        fill(dist.begin(),dist.end(),-1);
        q[0]=s;dist[s]=0;
        int m=1;
        for(int i=0;i<m;i++){
            int u=q[i];
            for(int k=head[u];k>=0;k=edges[k].next){
                auto &e=edges[k];
                if(e.cap&&dist[e.v]<0) {
                    dist[e.v]=dist[u]+1;q[m++]=e.v;
                    if(e.v==t)return true;
                }
            }
        }
        return false;
    }
    Z send(int u,int t,Z need){
        if(u==t)return need;
        Z sent;
        for(int &k=it[u];k>=0;k=edges[k].next){
            auto &e=edges[k];
            if(e.cap&&dist[e.v]==dist[u]+1){
                Z f=send(e.v,t,min(need,e.cap));
                if(!f)continue;
                e.cap=e.cap-f;edges[k^1].cap=edges[k^1].cap+f;
                sent=sent+f;need=need-f;if(!need)return sent;
            }
        }
        return sent;
    }
    Z gap(int s,int t,Z need){
        while(need && bfs(s,t)){
            it=head;
            Z got=send(s,t,need);
            assert(got);need=need-got;
        }
        return need;
    }
};
struct Arc {int j,h,lo,hi;U bit,w;};
struct Type {int zone;U code;};
struct Prog {int start,step,size;
    int last()const{return start+(size-1)*step;}
};
struct Prefix {vector<int> cnt; U odd;};
struct Run {int start; vector<int> ids; vector<U> word; vector<int> cnt;};
struct Point {int a,b;U len,odd;vector<int> cnt;};
struct Fail {int a,b;U mask;Z gap;vector<Type> selected;};
struct Solver{
    int d,n,g,limit,first,last;
    bool full;
    U mask,covered=0,direct=0,mixed=0,split=0,even=0;
    vector<Arc> terms,active;
    vector<vector<Prog>> lft,rgt;
    vector<Run> runs;
    vector<Type> all,rows;
    vector<int> projection;
    vector<U> scale;
    map<int,Prefix> prefix;
    vector<Fail> bad;
    Flow flow;
    set<pair<int,int>> visited;
    bool read(){
        int count,rc;
        if(!(cin>>d>>g>>limit>>count>>rc>>first>>last))return false;
        assert(d>=1&&d<=28&&g>=1&&g<=62&&limit>0);
        n=2<<d;full=true;
        U total=0;
        lft.resize(d+1);rgt.resize(d+1);
        for(int z=0;z<count;z++){
            int j,k,lo,hi;U w;
            cin>>j>>k>>w>>lo>>hi;
            assert(j>=1&&j<=d&&k>=0&&k<g&&w>0);
            int h=1<<j;
            assert(!(lo%2||hi%2)&&0<=lo&&lo<=h&&h<=hi&&hi<=n);
            assert(w<(U(1)<<62)-total);total+=w;
            terms.push_back({j,h,lo,hi,U(1)<<k,w});
            if(lo||hi<n)full=false;
        }
        int at=0;
        map<pair<int,U>,int> index;
        for(int z=0;z<rc;z++){
            int band,zone,pairs,period;
            cin>>band>>zone>>pairs>>period;
            assert(0<=band&&band<=d&&pairs>0&&period>0&&period<=pairs);
            int stop=at+2*pairs;
            assert(at>=(band?1<<band:0)&&stop<=(2<<band));
            for(auto t:terms)assert((at>=t.lo||stop<=t.lo)&&(at>=t.hi||stop<=t.hi));
            Run r;r.start=at;
            for(int a=0;a<period;a++){
                U x;cin>>x;assert(x<(U(1)<<g));
                for(int parity=0;parity<2;parity++){
                    if(parity)x^=(U(1)<<g)-1;
                    auto key=make_pair(zone,x);
                    if(index.find(key)==index.end()){
                        index[key]=int(all.size());all.push_back({zone,x});
                    }
                    r.ids.push_back(index[key]);r.word.push_back(x);
                }
            }
            runs.push_back(move(r));
            for(int a=at;a<at+2*period;a++){
                int m=1+(stop-1-a)/(2*period);
                lft[band].push_back({a,2*period,m});
                rgt[band].push_back({a+1,2*period,m});
            }
            at=stop;
        }
        assert(at==n&&cin);
        vector<int> cnt(all.size());
        for(int i=0;i<int(runs.size());i++){
            auto &r=runs[i];r.cnt=cnt;
            int right=i+1<int(runs.size())?runs[i+1].start:n;
            for(int a=0;a<int(r.ids.size());a++)
                cnt[r.ids[a]]+=1+(right-r.start-1-a)/int(r.ids.size());
        }
        return true;
    }
    const Prefix& counts(int x) {
        auto memory=prefix.find(x);
        if(memory!=prefix.end())return memory->second;
        auto p=upper_bound(runs.begin(),runs.end(),x,
            [](int a,const Run &b){return a<b.start;});
        const auto &r=*--p;
        int length=x-r.start, per=int(r.ids.size());
        Prefix out{r.cnt,(x&1)?r.word[(length-1)%per]:0};
        for(int i=0;i<min(length,per);i++)
            out.cnt[r.ids[i]]+=1+(length-1-i)/per;
        return prefix.emplace(x,move(out)).first->second;
    }
    Point point(int a,int b){
        auto &left=counts(a);auto &right=counts(b);
        Point p{a,b,U(b-a),left.odd,vector<int>(rows.size())};
        for(int k=0;k<int(all.size());k++)p.cnt[projection[k]]+=right.cnt[k]-left.cnt[k];
        return p;
    }
    int residual(const Point &p,const Arc &w,int c){
        int rem=(w.h-max(p.a,w.lo)+1)/2;
        if((p.a&1)&&p.a>=w.lo&&bool(p.odd&w.bit)==bool(c))rem--;
        return rem;
    }
    bool check(const Point &p,const Point &q,bool exact){
        if(exact){
            if(!visited.emplace(p.a,p.b).second)return true;
            direct++;
        }else mixed++;
        int m=int(rows.size()),s=m+3*int(active.size()),t=s+1;
        flow.init(t+1);scale.resize(m);
        Z target,supply;
        for(int i=0;i<m;i++) {
            U a=p.cnt[i],b=q.cnt[i];
            scale[i]=a*q.len+b*p.len;if(!scale[i])continue;
            Z dem;
            for(const auto &w:active)dem=dem+mul(w.w,a*(w.h-q.a)+b*(w.h-p.a));
            target=target+dem;flow.add(s,i,dem);
        }
        int v=m;
        for(const auto &w:active) {
            for(int i=0;i<m;i++)if(scale[i]&&rows[i].zone<w.hi){
                int dest=rows[i].zone<w.lo?2:int(bool(rows[i].code&w.bit));
                flow.add(i,v+dest,mul(w.w,scale[i]));
            }
            for(int c=0;c<2;c++){
                Z cap=mul(w.w,residual(p,w,c)*q.len+residual(q,w,c)*p.len);
                supply=supply+cap;flow.add(v+c,t,cap);
            }
            if(w.lo){
                Z cap=mul(w.w,max(0,w.lo-p.a)*q.len+max(0,w.lo-q.a)*p.len);
                supply=supply+cap;flow.add(v+2,t,cap);
            }
            v+=3;
        }
        assert(target==supply);
        Z shortage=flow.gap(s,t,target);
        if(!shortage)return true;
        if(exact){
            Fail f{p.a,p.b,mask,shortage,{}};
            for(int i=0;i<m;i++)if(scale[i]&&flow.dist[i]>=0)f.selected.push_back(rows[i]);
            assert(!f.selected.empty());bad.push_back(move(f));
        }
        return false;
    }
    bool done()const{return int(bad.size())>=limit;}
    void box(Prog a,Prog b){
        U volume=U(a.size)*b.size;
        if(full&&!((a.start|b.start)&1)){even+=volume;return;}
        vector<Point> corners;
        for(int x=0;x<1+(a.size>1);x++)for(int y=0;y<1+(b.size>1);y++){
            corners.push_back(point(x?a.last():a.start,y?b.last():b.start));
            check(corners.back(),corners.back(),true);if(done())return;
        }
        for(int i=0;i<int(corners.size());i++)for(int k=i+1;k<int(corners.size());k++){
            if(check(corners[i],corners[k],false))continue;
            split++;
            if(a.size>=b.size){
                int m=a.size/2;
                box({a.start,a.step,m},b);
                if(!done())box({a.start+m*a.step,a.step,a.size-m},b);
            }else{
                int m=b.size/2;
                box(a,{b.start,b.step,m});
                if(!done())box(a,{b.start+m*b.step,b.step,b.size-m});
            }
            return;
        }
        covered+=volume;
    }
    void solve(){
        for(int diff=0;diff<d;diff++)for(int i=1;i+diff<=d;i++){
            int j=i+diff;
            if(first&&(first!=i||last!=j))continue;
            active.clear();mask=0;visited.clear();prefix.clear();
            for(auto w:terms)if(i<=w.j&&w.j<=j){
                mask|=w.bit;active.push_back(w);
            }
            map<pair<int,U>,int> index;
            projection.clear();rows.clear();
            for(auto v:all){
                v.code&=mask;
                auto key=make_pair(v.zone,v.code);
                if(index.find(key)==index.end()){
                    index[key]=int(rows.size());rows.push_back(v);
                }
                projection.push_back(index[key]);
            }
            for(auto a:lft[i-1])for(auto b:rgt[j]){
                box(a,b);if(done())return;
            }
        }
        if(!first&&bad.empty())assert(covered+even==(U(n)*n-4)/3);
    }
    void output(){
        cout<<covered<<" "<<even<<" "<<direct<<" "<<mixed<<" "<<split<<" "<<bad.size();
        for(auto &f:bad){
            cout<<" "<<f.a<<" "<<f.b<<" "<<f.mask<<" "<<f.gap.hi<<" "<<f.gap.lo<<" "<<f.selected.size();
            for(auto &v:f.selected)cout<<" "<<v.zone<<" "<<v.code;
        }
        cout<<endl;
    }
};
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    for(;;){
        Solver s;if(!s.read())return 0;s.solve();s.output();
    }
}
