// Complementary row pairs. All cuts are checked by counting coincidences.
#include <algorithm>
#include <iostream>
#include <cstdint>
using namespace std;
using I=int64_t;
int n,g,d,code[512],w[8][6],t[8];
I W[8],blocks=0,bounds=0,points=0,retests=0,refined=0,sizes=0;
bool refine(int a,int b,int M){
    ++refined;
    int y=code[a-1]&M;
    int F=0,q[6]={};
    I need=0;
    for(int x=a;x<b;x++)if((code[x]&M)==y){
        ++F;
        for(int h=0;h<g;h++)q[h]+=((code[x]^code[a-1])>>h)&1;
    }
    for(int j=0;j<d;j++)if(a<t[j]&&t[j]<b)need+=I(t[j]-a)*W[j];
    for(int z=F;z>=1;--z){
        ++sizes;
        I coarse=0,good=0;
        for(int j=0;j<d;j++)if(a<t[j]&&t[j]<b){
            int p=(t[j]-a)/2;
            for(int h=0;h<g;h++){
                int bit=(M>>h)&1;
                int lo=bit?0:max(1,z+q[h]-F),hi=min(q[h],z);
                if(lo>hi)return true;  // a required majority color is absent
                auto cap=[=](int x){return min(p+1,x)+min(p,z-x);};
                coarse+=w[j][h]*min(z,p+1-bit);
                good+=w[j][h]*min(cap(lo),cap(hi));
            }
        }
        if((b-a)*coarse>=z*need)break;
        if((b-a)*good<z*need)return false;
    }
    return true;
}
bool paired(){
    for(int j=0;j<d;++j){
        W[j]=0;
        for(int h=0;h<g;++h)W[j]+=w[j][h];
        if(!W[j])return false;
    }
    for(int i=0;i<d;++i)for(int M=1;M<(1<<g);++M){
        int prev=i?t[i-1]:0;
        bool seen[64]={};
        for(int a=t[i]-1;a>prev;a-=2){
            int y=code[a-1]&M;
            if(seen[y])continue;
            seen[y]=true;
            I total=0,excess=0,D=0;
            int p[513]={};
            for(int x=0;x<n;++x)p[x+1]=p[x]+((code[x]&M)==y);
            for(int j=i;j<d;++j){
                total+=W[j];D+=(t[j]-a)*W[j];
                for(int h=0;h<g;++h)excess+=w[j][h]*(((M>>h)&1)?1:-1);
                if(excess<=0)continue;
                ++blocks;
                int last=n;
                if(j+1<d)last=int(min<I>(n,t[j+1]+(excess-1)/W[j+1]));
                // Added pairs contribute at most one match each.
                I gap=t[j]-a-2*(p[t[j]]-p[a])-1;
                if(gap*D>=(last-a)*excess){++bounds;continue;}
                for(int b=t[j]+1;b<=last;++b){
                    ++points;
                    I sub=0;
                    for(int k=j+1;k<d&&t[k]<b;++k)sub+=(b-t[k])*W[k];
                    if(sub>=excess)break;
                    for(int a0=a;a0>prev;a0-=2)if((code[a0-1]&M)==y){
                        if(a0<a)++retests;
                        I D0=D+(a-a0)*total;
                        if((b-a0)*(D0-excess)>=2*(p[b]-p[a0])*(D0-sub))break;
                        if(!refine(a0,b,M))return false;
                    }
                }
            }
        }
    }
    return true;
}
int main(){
    int count=0;
    while(cin>>d>>g){
        if(d<4||d>8||g<1||g>6)return 1;
        n=1<<(d+1);
        for(int x=0;x<n;x+=2){
            if(!(cin>>code[x])||code[x]<0||code[x]>=1<<g)return 1;
            code[x+1]=code[x]^((1<<g)-1);
        }
        for(int j=0;j<d;++j){
            t[j]=1<<(j+1);
            for(int h=0;h<g;++h)if(!(cin>>w[j][h])||w[j][h]<0||w[j][h]>1000000)return 1;
        }
        if(!paired())return 2;
        reverse(code,code+n);
        for(int j=0;j<d;j++)t[j]=n-(1<<(d-j));
        for(int j=0;j<d/2;++j)swap(w[j],w[d-1-j]);
        if(!paired())return 3;
        ++count;
    }
    cout<<"seeds "<<count<<" blocks "<<blocks<<" direct "<<bounds<<" points "<<points
        <<" retests "<<retests<<" refined "<<refined<<" sizes "<<sizes<<" flows 0"<<endl;
}
