// Independent of the budgets. Integer endpoint tests of the three interval lemmas.
#include <iostream>
#include <algorithm>
#include <cstdint>
#include <cstdlib>
using namespace std;
using I=int64_t;
constexpr int p=32,N=64;
int mode,g,c,H[p],P[p],mask;
I w[5],m,W,L[N],R[N],cnt[6],masks[6];
void require(I a,int r,int s,int step){
    ++cnt[mode];
    if(a<0){
        cout<<"FAIL "<<mode<<" M "<<mask<<" r "<<r<<" s "<<s<<" step "<<step<<" gap "<<a<<endl;
        exit(2);
    }
}
// Half-interval pressure. A Side consists of its indicated initial lengths,
// each optionally extended by any number of complete periods.
struct Mean{I a,b;};
struct Side{
    I *x; int lo,hi; bool more;
    int first(int n)const{return max(lo,n);}
    bool available(int n)const{return n>=lo && (n<=hi||more);}
    // Complete periods precede a variable suffix of the header. Their
    // location is immaterial to a sum, but the suffix depends on the residue.
    int base(int n)const{return n<=hi?n:hi-p+1+(n-hi-1)%p;}
    // Extremum of prefix averages. For maximize=true use (b*y-a*(W-y))_+.
    // Otherwise use min((b+a)*y,a*W). The output omits the divisor b or a.
    Mean extremum(bool maximize,bool invert,I a,I b,int begin,int end=10000)const{
        I sum=0,period=0;
        Mean ans={maximize?-1:1000000*W,1};
        auto val=[&](I v){
            if(invert)v=W-v;
            return maximize?max(I(0),b*v-a*(W-v)):min((a+b)*v,a*W);
        };
        auto offer=[&](I v,I n){
            I diff=v*ans.b-ans.a*n;
            if(maximize?diff>0:diff<0)ans={v,n};
        };
        if(more){
            if(end!=10000)exit(4);
            for(int i=0;i<p;i++)period+=val(R[i]);
            offer(period,p);
        }
        for(int n=1;n<=hi;n++){
            sum+=val(x[n-1]);
            if(n<lo||n>end)continue;
            if(n>=begin)offer(sum,n);
            else if(more){
                int k=(begin-n+p-1)/p;
                offer(sum+k*period,n+k*p);
            }
        }
        return ans;
    }
    I get(int i,bool invert,int length)const{
        I y=i<length?x[i]:R[(i-length)%p];
        return invert?W-y:y;
    }
};
I shortCuts=0,tailAttempts=0;
void ordinary(Side near,Side far,bool inv){
    // Near and far lengths both at least 5.
    I a=mode==3?5:0,b=mode==3?32:1;
    auto x=near.extremum(true,inv,a,b,5);
    auto y=far.extremum(false,inv,1,1,5);
    require(y.a*x.b*b-x.a*y.b,5,5,inv);
    I sum=0;
    for(int r=1;r<=4;++r){
        sum+=near.get(r-1,inv,r);
        if(!near.available(r))continue;
        int start=max(far.hi+1,48);
        for(int s=far.first(r);far.available(s);s++){
            if(s==start+p){
                I gain=0;
                for(int i=0;i<p;i++)gain+=min(r*W,(r+start)*(inv?W-R[i]:R[i]));
                require(gain-p*sum,r,s,15);
                break;
            }
            int base=far.base(s);
            if(base<far.lo)continue;
            // The entire remaining tail may be certified by one comparison.
            ++tailAttempts;
            y=far.extremum(false,inv,r,s,s);
            if(y.a>=sum*y.b)break;
            ++shortCuts;
            I gap=0;
            for(int i=0;i<r;i++)gap-=max(I(0),(r+s)*near.get(i,inv,r)-r*W);
            for(int i=0;i<s;i++)gap+=min(r*W,(r+s)*far.get(i,inv,base));
            require(gap,r,s,10+inv);
        }
    }
}
void test(){
    Side left={L,(mode==3?9:mode>=4?41:mode==2?33:1),mode==2||mode>=4?64:32,mode!=1&&mode!=3};
    Side right={R,1,mode==3?48:32,mode!=3};
    if(mode<=3)ordinary(left,right,false);
    if(mode>=1 && mode!=5)ordinary(right,left,true);
    if(mode==3){
        auto x=left.extremum(true,false,1,4,17);
        auto y=right.extremum(false,false,2,1,33);
        require(2*y.a*x.b-x.a*y.b,17,33,20);
    }
    if(mode>=4){
        // A = minimum regular target, B = maximum regular target, C = minimum header target.
        I a=mode==4?29:38,b=mode==4?90:84,c0=mode==4?10:6;
        auto y=right.extremum(false,false,b,100-b,16);
        I N1=y.a,D1=y.b*b;
        I K=0,J=0,maxExcess=0;
        for(int i=0;i<p;i++)K+=max(I(0),100*R[i]-a*W);
        I slack=p*(100-a)*N1-K*D1;
        require(slack,32,16,21);
        for(int h=1;h<=32;h++){
            J+=max(I(0),100*L[p+h-1]-c0*W);
            if(h>=9)maxExcess=max(maxExcess,J*D1-h*(100-c0)*N1);
        }
        require(slack*(100-b)-(100-a)*maxExcess,32,16,22);
    }
}

int bit(int j,int x){return mask>>(2*j+(x>>j&1))&1;}
void run(){
    int bound=1<<(2*(g+(m>0)));
    for(mask=0;mask<bound;mask++){
        // A selected restricted color without the corresponding ordinary one is dominated.
        if(m && ((mask>>(2*g)&3)&~(mask>>(2*c)&3)))continue;
        // Mixed full and empty directions lie on the chord of their two extremes.
        bool full=false,empty=false;
        for(int j=0;j<g;j++)if(!m||j!=c){
            int k=mask>>(2*j)&3;full|=k==3;empty|=k==0;
        }
        if(full&&empty)continue;
        ++masks[mode];
        I U[16],V[16];
        for(int x=0;x<(1<<g);x++){
            I y=0;
            for(int j=0;j<g;++j)y+=w[j]*bit(j,x);
            y-=m*bit(c,x);
            U[x]=y+m*(mask>>(2*g+(x>>c&1))&1);
            V[x]=y+m;
        }
        int q=(mode==2||mode>=4)?p:0;
        for(int i=0;i<N;i++){
            R[i]=U[P[i%p]];
            L[i]=(mode&&i>=q&&i<q+p)?(i-q>=8?V:U)[H[p-1-(i-q)]]:R[i];
        }
        test();
    }
}
int main(){
    int n=0;
    while(cin>>mode>>g>>m>>c){
        if(g<3||g>4||mode<0||mode>5||c<0||c>=g)return 1;
        W=0;
        for(int j=0;j<g;++j){cin>>w[j];if(w[j]<0)return 1;W+=w[j];}
        if(m<0||m>w[c]||W<=0||W>10000000)return 1;
        for(int& x:H)if(!(cin>>x)||x<0||x>=1<<g)return 1;
        for(int& x:P)if(!(cin>>x)||x<0||x>=1<<g)return 1;
        run();++n;
    }
    cout<<"tail attempts "<<tailAttempts<<" short cuts "<<shortCuts<<endl;cout<<"period charts "<<n<<endl;
    for(int i=0;i<6;++i)cout<<"mode "<<i<<" masks "<<masks[i]<<" comparisons "<<cnt[i]<<endl;
}
