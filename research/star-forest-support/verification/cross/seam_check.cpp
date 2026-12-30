// Independent tests on the histograms from seam_geom.py.
// A histogram is split into q+1 consecutive regions at the active cuts.
#include <bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error assertions
#endif
using I=long long;
struct Point{
    int hist[3][64]{},L=0,H[2]{};
    void read(int q){
        int n;cin>>n;
        while(n--){
            int j,m,v;cin>>j>>m>>v;
            assert(0<=m&&m<64&&v>0&&j>=0&&j<=q);
            hist[j][m]+=v; L+=v;
            for(int k=j;k<q;k++)H[k]+=v;
        }
        assert(L<=512);
    }
};
struct Matrix{
    int val[64]{},need[64][2]{},supply[2][5][2][2]{};
    int selected[5][2][2]{},tot[2]{};
    void piece(const Point&p,const Point&r,int q,int g){
        for(int j=0;j<=q;j++)for(int m=0;m<64;m++)if(p.hist[j][m]){
            int n=p.hist[j][m];
            val[m]+=n*r.L;
            for(int k=0;k<q;k++){
                need[m][k]+=n*r.H[k];
                if(j<=k)for(int a=0;a<g;a++)
                    supply[k][a][(m>>a)&1][m>>5]+=n*r.L;
            }
        }
    }
    void mix(const Point&p,const Point&r,int q,int g){
        piece(p,r,q,g);piece(r,p,q,g);
    }
    void toggle(int m,int sign,int q,int g){
        for(int k=0;k<q;k++)tot[k]+=sign*need[m][k];
        for(int a=0;a<g;a++)selected[a][(m>>a)&1][m>>5]+=sign*val[m];
    }
    int gain(int k,int a,int rule=0){
        int x=-tot[k];
        for(int z=0;z<2;z++){
            int *U=supply[k][a][z],*V=selected[a][z];
            if(rule==0)x+=min(U[1]+U[0],V[1]+V[0]);
            if(rule==1){assert(!U[0]);x+=min(U[1],V[1]);}
            if(rule==2){assert(U[1]>=V[1]);x+=V[1]+min(U[0],V[0]);}
        }
        return x;
    }
};
using Weights=array<int,4>;
struct Scan{
    int id,r,s,q,c,np,nv,g,a,clone;
    vector<Weights> bounds[2];
    vector<Point> base,ray;
    Matrix *full,*limited,*original;
    int mask[64],n;bool variable;
    I cuts=0,nets=0;
    void hull(int k){
        if(r){
            bool low=s==2&&k==0;
            for(int ac:{low?480:500,low?500:540})
                for(int x:{low?240:260,300})for(int y:{250,300})
                    bounds[k].push_back({x,y,ac-x,1000-y-ac});
        }else{
            int l[]={s?255:260,s?340:339,s?255:135},h=s?490:500;
            // Enumerate vertices by integer permille grid with at least two tight coordinates.
            for(int x=l[0];x<=h;x++)for(int y=l[1];y<=h;y++){
                int z=1000-x-y;
                if(z<l[2]||z>h)continue;
                if((x==l[0]||x==h)+(y==l[1]||y==h)+(z==l[2]||z==h)>=2)
                    bounds[k].push_back({x,y,z,0});
            }
        }
        assert(!bounds[k].empty());
    }
    void leaf(){
        ++cuts;
        I loss[2]={};
        for(int k=0;k<q;k++){
            I coef[4]={};
            for(int i=0;i<a;i++){
                I v=full->gain(k,i);
                if(s)coef[i]=v;
                else if(c<0)coef[i]=128*v;
                else coef[i]=127*v+full->gain(k,i,c>(4<<k)?1:2);
            }
            I low=LLONG_MAX;
            for(auto &w:bounds[k]){
                I d=0;for(int i=0;i<a;i++)d+=coef[i]*w[i];
                low=min(low,d);
            }
            loss[k]=low*32; // original weights denominator 1000, scale 32000
            if(s){
                I same=full->gain(k,a)-coef[clone];
                I change=variable?limited->gain(k,a)+original->gain(k,clone)-coef[clone]:same;
                loss[k]*=4; // 128000 allows integer factors also for 2/256
                loss[k]+=min(4000*same,(2000>>k)*change);
            }
        }
        assert(loss[0]*5+loss[1]*4>=0&&loss[0]+3*loss[1]>=0);
    }
    void split(int b){
        if(!b){leaf();return;}
        split(b-1);
        int m=mask[b-1];
        full->toggle(m,1,q,g);
        if(variable){limited->toggle(m,1,q,g);original->toggle(m,1,q,g);}
        split(b-1);
        full->toggle(m,-1,q,g);
        if(variable){limited->toggle(m,-1,q,g);original->toggle(m,-1,q,g);}
    }
    void test(Matrix&x,Matrix*y=nullptr,Matrix*z=nullptr){
        nets++;n=0;full=&x;limited=y;original=z;variable=y!=nullptr;
        for(int m=0;m<64;m++)if(x.val[m])mask[n++]=m;
        assert(n<24);split(n);
    }
    void work(){
        a=r?4:3;g=a+bool(s);clone=r?2:1;
        for(int j=0;j<q;j++)hull(j);
        base.resize(np);ray.resize(nv);
        for(auto&v:base)v.read(q);
        for(auto&v:ray)v.read(q);
        for(int i=0;i<np;i++)for(int j=0;j<=i;j++){
            Matrix A;A.mix(base[i],base[j],q,g);test(A);
            if(s)for(auto&z:ray){
                Matrix L,B=A;
                for(int t:{i,j}){L.mix(base[t],z,q,g); B.mix(base[t],z,q,g);}
                test(B,&L,&A);
            }
        }
        for(int i=0;i<nv;i++)for(int j=0;j<=i;j++){
            if(!s&&i==3&&j==0)continue;
            Matrix L;L.mix(ray[i],ray[j],q,g);
            if(!s)test(L);
            else for(auto&v:base){
                Matrix A,B=L;
                for(int t:{i,j}){A.mix(v,ray[t],q,g);B.mix(v,ray[t],q,g);}
                test(B,&L,&A);
            }
        }
        if(!s)for(auto&v:base)for(auto&w:ray){Matrix A;A.mix(v,w,q,g);test(A);}
    }
};
int main(){
    I tests[13]{},cuts[13]{};
    while(true){
        Scan z;
        if(!(cin>>z.id>>z.r>>z.s>>z.q>>z.c>>z.np>>z.nv))break;
        z.work();tests[z.id]+=z.nets;cuts[z.id]+=z.cuts;
    }
    I total=0;
    for(int i=0;i<13;i++){
        assert(cuts[i]>0);cout<<"mode "<<i<<" networks "<<tests[i]<<" cuts "<<cuts[i]<<endl;
        total+=cuts[i];
    }
    cout<<"total "<<total<<endl;assert(total==111298582);
}
