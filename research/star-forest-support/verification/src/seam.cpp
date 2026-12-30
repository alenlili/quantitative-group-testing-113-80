// Exact class cuts for one/two active ranks. C++14, no libraries.
// Usage: seam 128 [mode-index] [locked-denominator]. See the interpolation appendix.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <set>
#include <tuple>
#include <vector>
using namespace std;
using I=long long;
using W=array<int,4>;
const int N=64,G=5,S=192000;
struct Geo{
  int len=0,h[2]{},cnt[N]{},sup[2][2][G][2]{};
};
struct Bi{
  int cap[N]{},want[2][N]{},sup[2][2][G][2]{};
  void add(const Geo&a,const Geo&b){
    for(int m=0;m<N;m++){
      cap[m]+=a.cnt[m]*b.len;
      for(int j=0;j<2;j++)want[j][m]+=a.cnt[m]*b.h[j];
    }
    for(int j=0;j<2;j++)for(int z=0;z<2;z++)for(int g=0;g<G;g++)
      for(int t=0;t<2;t++)sup[j][z][g][t]+=a.sup[j][z][g][t]*b.len;
  }
  void mix(const Geo&a,const Geo&b){add(a,b);add(b,a);}
};
struct Param{
  int id,ranks,ns,ct; // ns leftmost bands sparse, ct is four times cut/t (0 for no cut)
  bool root;
};
vector<Param> modes(){
 vector<Param> v;
 for(bool r:{false,true})for(auto z:vector<pair<int,int>>{{1,1},{2,1},{2,2}})
   v.push_back({int(v.size()),z.first,z.second,0,r});
 for(int e:{1,2})for(int c:{3,6,12})if(c<4*(1<<e))
   v.push_back({int(v.size()),e,0,c,false});
 for(int e:{1,2})v.push_back({int(v.size()),e,0,-1,false});
 return v;
}
struct Trial{
  Param p;
  int T,den,ng,clone,cols;
  I nets=0,cuts=0;
  vector<W> hull[2]; // Main colours A..D per rank. Fractions in units of S.
  vector<int> words[2];
  Trial(Param _p,int _t,int _d):p(_p),T(_t),den(_d){
    ng=p.root?4:3;clone=p.root?2:1;
    cols=ng+int(!p.ct);
    for(int j=0;j<p.ranks;j++){
      if(p.root){
        bool low=j+1<p.ns;
        for(int a:{low?240:260,300})for(int b:{250,300})for(int y:{low?480:500,low?500:540}){
          auto v=[&](int x){return x*S/1000;};
          hull[j].push_back({v(a),v(b),v(y-a),v(1000-y-b)});
        }
      }else{
        int l[3],h[3];
        if(p.ct){
          l[0]=260;l[1]=339;l[2]=135;
          h[0]=h[1]=h[2]=500;
        }else{
          l[0]=l[2]=255;l[1]=340;
          h[0]=h[1]=h[2]=490;
        }
        for(int q=0;q<3;q++)for(int r=0;r<4;r++){
          int w[3];int u=(q+1)%3,v=(q+2)%3;
          w[u]=(r&1)?l[u]:h[u];w[v]=(r&2)?l[v]:h[v];
          w[q]=1000-w[u]-w[v];
          if(w[q]<l[q]||w[q]>h[q])continue;
          auto scale=[](int x){return x*S/1000;};
          // Endpoints in permille.
          hull[j].push_back({scale(w[0]),scale(w[1]),scale(w[2]),0});
        }
      }
      assert(!hull[j].empty());
      for(auto w:hull[j])assert(w[0]+w[1]+w[2]+w[3]==S);
    }
    for(int k=0;k<2;k++){
      int t=T<<k,first=0;
      auto& z=words[k];z.assign(t<<p.ranks,0);
      int mask=(1<<cols)-1;
      for(int i=0;i<=p.ranks;i++){
        int start=(t<<i)/2,stop=t<<i;
        int alt=i<p.ns?(p.root?5:2):4;
        int special=i<p.ns?(p.root?9:4):0;
        for(int x=start;x<stop;x+=2){
          int m=first^(((x-start)/2)%2?alt:0);
          if(x>start && x+2<stop)m^=special;
          if(!p.ct){
            int flag=(x==start && i==p.ns-1)||(x+2==stop && i+1==p.ns-1);
            m|=(((m>>clone)&1)^flag)<<ng;
          }
          if(p.ct && x<p.ct*t/4)m|=32;
          z[x]=m;z[x+1]=m^mask;
        }
        first^=alt^((p.root&&i+1<p.ns)?10:5);
      }
    }
  }
  Geo point(int a,int b,int k=0){
    Geo v;int t=T<<k;
    v.len=b-a;
    for(int j=0;j<p.ranks;j++)v.h[j]=(t<<j)-a;
    for(int i=a;i<b;i++){
      int m=words[k][i];v.cnt[m]++;
      for(int j=0;j<p.ranks;j++)if(i<(t<<j))
        for(int g=0;g<cols;g++)v.sup[j][m>>5][g][(m>>g)&1]++;
    }
    return v;
  }
  Geo growth(const Geo&v,int a,int b){
    Geo w=point(a,b,1);w.len-=v.len;
    for(int j=0;j<p.ranks;j++)w.h[j]-=v.h[j];
    for(int m=0;m<N;m++){w.cnt[m]-=v.cnt[m];assert(w.cnt[m]>=0);}
    for(int j=0;j<p.ranks;j++)for(int z=0;z<2;z++)for(int g=0;g<cols;g++)
      for(int r=0;r<2;r++){w.sup[j][z][g][r]-=v.sup[j][z][g][r];assert(w.sup[j][z][g][r]>=0);}
    return w;
  }
  struct Acc{
    int val[2]{},x[2][G][2]{};
    void more(const Bi&b,int m,int s,int n){
      for(int j=0;j<2;j++)val[j]+=s*b.want[j][m];
      int z=m>>5;
      for(int g=0;g<n;g++)x[z][g][(m>>g)&1]+=s*b.cap[m];
    }
    int slack(const Bi&b,int j,int g,int locked)const{
      int ret=-val[j];
      for(int r=0;r<2;r++){
        if(!locked)
          ret+=min(x[0][g][r]+x[1][g][r],b.sup[j][0][g][r]+b.sup[j][1][g][r]);
        else if(locked==1)ret+=min(x[1][g][r],b.sup[j][1][g][r]);
        else ret+=x[1][g][r]+min(x[0][g][r],b.sup[j][0][g][r]);
      }
      return ret;
    }
  };
  bool test(const Bi&all,const Bi&main,const Bi&extra,int mode){
    vector<int>M;
    for(int m=0;m<N;m++)if(all.cap[m])M.push_back(m);
    int k=int(M.size());assert(k<24);nets++;
    int prev=0;
    Acc A,B,C;
    for(int u=0;u<(1<<k);u++){
      int v=u^(u>>1);
      if(u){
        int pos=__builtin_ctz((unsigned)(v^prev)),m=M[pos];
        int sign=(v>>pos&1)?1:-1;
        A.more(all,m,sign,cols);
        if(mode){
          B.more(main,m,sign,cols);
          C.more(extra,m,sign,cols);
        }
      }
      prev=v;cuts++;
      I loss[2]{};
      W picked[2]{};
      for(int j=0;j<p.ranks;j++){
        I coeff[4]{};
        for(int g=0;g<ng;g++){
          I f=A.slack(all,j,g,0);
          if(p.ct)f=(den-1)*f+A.slack(all,j,g,(4<<j)<p.ct?1:2);
          coeff[g]=f;
        }
        I val=1LL<<61;
        for(auto w:hull[j]){
          I z=0;for(int g=0;g<ng;g++)z+=I(w[g])*coeff[g];
          if(z<val){val=z;picked[j]=w;}
        }
        if(!p.ct){
          int lo=2*S/(T<<j),hi=S/32;
          assert(2*S%(T<<j)==0 && hi>=lo);
          int add=A.slack(all,j,ng,0)-coeff[clone];
          int part=mode?B.slack(main,j,clone,0)+C.slack(extra,j,ng,0)-coeff[clone]:add;
          val+=min(I(hi)*add,I(lo)*part);
        }
        loss[j]=val;
      }
      if(5*loss[0]+4*loss[1]<0||loss[0]+3*loss[1]<0){
        cout<<"FAIL "<<p.id<<" mode "<<mode<<" masks";
        for(int i=0;i<k;i++)if(v>>i&1)cout<<' '<<M[i];
        for(int j=0;j<p.ranks;j++){
          cout<<" loss "<<loss[j]<<" at";for(int g:picked[j])cout<<' '<<g;
        }
        cout<<endl;return false;
      }
    }
    return true;
  }
  struct Block{set<int> ends,dirs;};
  vector<Block> ranges(bool right){
    int lo=right?(T<<(p.ranks-1)):T/2,hi=lo*2;
    vector<int> br{lo};int c=p.ct*T/4;
    if(lo<c&&c<hi)br.push_back(c);
    if(p.id==6 && right)br.push_back(T*3/2);
    br.push_back(hi);
    vector<Block> out;
    for(unsigned k=1;k<br.size();k++){
      int l=br[k-1],r=br[k];
      int s=l+int(right),t=r-1+int(right);
      {
        for(int i=0;i<3;i++){
          out.push_back({{s++},{l}});
          out.push_back({{t--},{r}});
        }
      }
      for(int i=s;i<s+4;i++)out.push_back({{i,t-(t-i)%4},{l,r}});
    }
    return out;
  }
  bool run(){
    for(auto x:ranges(false))for(auto y:ranges(true)){
      if(!p.ct&&!((*x.ends.begin()|*y.ends.begin())&1))continue;
      if(p.ct>0 && (*x.ends.begin()>=p.ct*T/4||*y.ends.rbegin()<=p.ct*T/4))continue;
      vector<Geo>P,V;
      for(int a:x.ends)for(int b:y.ends)P.push_back(point(a,b));
      for(int a:x.dirs)for(int b:y.dirs){
        V.push_back(growth(P[0],*x.ends.begin()+a,*y.ends.begin()+b));
      }
      Bi zero;
      for(unsigned i=0;i<P.size();i++)for(unsigned k=i;k<P.size();k++){
        Bi main;main.mix(P[i],P[k]);
        if(!test(main,zero,zero,0)){cout<<"  base "<<i<<" "<<k<<" "<<*x.ends.begin()<<" "<<*y.ends.begin()<<" "<<*x.ends.rbegin()<<" "<<*y.ends.rbegin()<<endl;return false;}
        if(!p.ct)for(auto &v:V){
          Bi all=main,extra;all.mix(P[i],v);all.mix(P[k],v);
          extra.mix(P[i],v);extra.mix(P[k],v);
          if(!test(all,main,extra,1))return false;
        }
      }
      for(unsigned i=0;i<V.size();i++)for(unsigned k=i;k<V.size();k++){
        if(p.ct && V.size()==4 && i==0 && k==3)continue;
        Bi extra;extra.mix(V[i],V[k]);
        if(p.ct && !test(extra,zero,zero,0)){cout<<"  extra "<<i<<" "<<k<<endl;return false;}
        if(!p.ct)for(auto &q:P){
          Bi all=extra,main;
          for(auto v:{i,k}){main.mix(q,V[v]);all.mix(q,V[v]);}
          if(!test(all,main,extra,2))return false;
        }
      }
      if(p.ct)for(auto &q:P)for(auto &v:V){
        Bi all;all.mix(q,v);if(!test(all,zero,zero,0)){cout<<"  hybrid "<<q.h[0]<<" "<<q.len<<" "<<v.h[0]<<" "<<v.len<<endl;return false;}
      }
    }
    cout<<"PASS "<<p.id<<" networks "<<nets<<" cuts "<<cuts<<endl;
    return true;
  }
};
int main(int argc,char**argv){
  int T=argc>=2?atoi(argv[1]):128;
  int id=argc>=3?atoi(argv[2]):-1;
  int den=argc>=4?atoi(argv[3]):128;
  assert(T>=64&&T<=1024&&T%16==0&&den>=1&&den<=512);
  bool ok=true;
  for(auto p:modes())if(id<0||p.id==id){
    Trial x(p,T,den);if(!x.run())ok=false;
  }
  return !ok;
}
