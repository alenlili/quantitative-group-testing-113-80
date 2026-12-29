// Independent replay of the lower bound. C# 5, no project or third-party library.
// Compile with /checked+ /optimize+. See PAPER.md for the proof rules.
using System;
using System.IO;
using System.Collections.Generic;
using System.Globalization;

internal static class Directed {
    const int MaxSide = 113, MaxShort = 92, Size = MaxSide*(MaxSide+1)/2+1;
    const long Bound = 100000000L;
    static readonly int[] left = new int[Size], right = new int[Size], mass = new int[Size];
    static readonly int[] three = {1,3,9,27,81,243,729,2187,6561,19683};
    static int Id(int a, int b) {
        if (a==0 || b==0) return 0;
        return a<b ? b*(b-1)/2+a : a*(a-1)/2+b;
    }
    static string Name(int r) { return left[r]+"x"+right[r]; }
    static void Ensure(bool ok, string message) {
        if (!ok) throw new InvalidDataException(message);
    }
    // All choices have a direction. Never exchange the two pure answers.
    struct Split {
        public ushort Zero, OneL, OneR, Two;
        public Split(int a, int b, int i, int j) {
            Zero=(ushort)Id(a-i,b-j); OneL=(ushort)Id(a-i,j);
            OneR=(ushort)Id(i,b-j); Two=(ushort)Id(i,j);
        }
    }
    static Split[] Cartesian(int r) {
        int a=left[r], b=right[r], t=0;
        Split[] all=new Split[(a+1)*(b+1)];
        for(int i=0;i<=a;i++) for(int j=0;j<=b;j++) {
            Split s=new Split(a,b,i,j);
            if(mass[s.Zero]+mass[s.OneL]+mass[s.OneR]+mass[s.Two]!=mass[r])
                throw new Exception("edge partition");
            all[t++]=s;
        }
        return all;
    }

    // Small budgets: keep unit edges as ordinary components. Enumerate ALL
    // multisets, even if their prefix was rejected. For each, propagate the
    // complete set of reachable ordered triples of child-state identifiers.
    sealed class Catalogue {
        public readonly List<string> states=new List<string>();
        public int[][] append;
        public int width, total;
        public Catalogue() { states.Add(""); }
        public void Index(int maxId) {
            width=maxId+1;
            var ids=new Dictionary<string,int>(StringComparer.Ordinal);
            for(int i=0;i<states.Count;i++) ids.Add(states[i],i);
            append=new int[width][];
            for(int r=0;r<width;r++) {
                int[] trans=new int[states.Count];
                append[r]=trans;
                bool single=(r>0 && ids.ContainsKey(((char)r).ToString()));
                for(int j=0;j<states.Count;j++) {
                    if(r==0) {trans[j]=j;continue;}
                    if(!single) {trans[j]=-1;continue;}
                    string s=states[j];
                    int at=0;
                    while(at<s.Length && s[at]>r) at++;
                    int dst;
                    trans[j]=ids.TryGetValue(s.Insert(at,((char)r).ToString()),out dst)?dst:-1;
                }
            }
        }
        public int Add(int parent, int r) {
            if(parent<0 || r>=width) return -1;
            return append[r][parent];
        }
    }
    static Catalogue terminal;
    static void Multisets(Catalogue src,Catalogue dst,Split[][] choices,
                          string prefix,int top,int cash,HashSet<int> possible) {
        dst.total++;
        if(possible.Count!=0 && prefix.Length>0) dst.states.Add(prefix);
        int radix=src.states.Count;
        for(int r=top;r>0;r--) {
            if(mass[r]>cash) continue;
            var next=new HashSet<int>();
            foreach(int code in possible) {
                int z=code%radix, o=(code/radix)%radix, t=code/radix/radix;
                foreach(var s in choices[r]) {
                    int a=src.Add(z,s.Zero), b=src.Add(src.Add(o,s.OneL),s.OneR), c=src.Add(t,s.Two);
                    if(a>=0 && b>=0 && c>=0) next.Add(a+radix*(b+radix*c));
                }
            }
            Multisets(src,dst,choices,prefix+(char)r,r,cash-mass[r],next);
        }
    }
    static Catalogue Exact() {
        Catalogue current=new Catalogue();
        current.states.Add(((char)1).ToString());
        current.total=2;
        for(int k=0;k<=3;k++) {
            int cap=1<<k, top=Id(cap,cap);
            if(k!=0) {
                var raw=new Split[top+1][];
                for(int i=1;i<=top;i++) raw[i]=Cartesian(i);
                var dst=new Catalogue();
                Multisets(current,dst,raw,"",top,three[k],new HashSet<int>{0});
                current=dst;
            }
            current.Index(top);
            int stripped=0;
            foreach(var s in current.states) if(s.IndexOf((char)1)<0) stripped++;
            // Verify the independent unit-edge shortcut as a consequence.
            var all=new HashSet<string>(current.states,StringComparer.Ordinal);
            foreach(var s in current.states) {
                int count=0;
                foreach(char r in s) count+=mass[r];
                Ensure(count<=three[k],"small capacity");
                string core=s.TrimEnd((char)1);
                Ensure(all.Contains(core),"deleting units");
                Ensure(all.Contains(s+new string((char)1,three[k]-count)),"adding units");
            }
            Console.WriteLine("k={0} multisets={1} feasible={2} feasible_without_units={3}",
                              k,current.total,current.states.Count,stripped);
        }
        return current;
    }
    // Index the coefficients by the same *mathematical* order as the certificate.
    // The verifier uses signed 64-bit arithmetic with checked operations.
    sealed class Form {
        public int[] col0, col1;
        public long[] factor0, factor1;
        public long norm, pure, mixed;
    }
    sealed class Stage {
        public int ncol;
        public long[][] w=new long[Size][]; // null denotes a proved impossible rectangle
        public Split[][] choices=new Split[Size][];
        public Form[] forms;
        public Dictionary<string,bool> cache=new Dictionary<string,bool>(StringComparer.Ordinal);
        public long calls, expanded, eliminated, tested, passed, biggest;
    }
    static readonly Stage[] db=new Stage[9];
    static int[] Numbers(StreamReader reader) {
        string s=reader.ReadLine();
        Ensure(s!=null,"truncated table");
        string[] tokens=s.Split(new char[]{' ','\t'},StringSplitOptions.RemoveEmptyEntries);
        return Array.ConvertAll(tokens,x=>int.Parse(x,NumberStyles.None,CultureInfo.InvariantCulture));
    }
    static void Load(string path) {
        long peakBase=0, peakCap=0, peakNorm=0;
        using(var file=new StreamReader(path)) {
            Ensure(file.ReadLine()=="QGT1","header");
            for(int level=3;level<=7;level++) {
                var h=Numbers(file);
                Ensure(h.Length==2 && h[0]==level && h[1]>0 && h[1]<=150,"column header");
                Stage curr=db[level];
                curr.ncol=h[1]; curr.forms=new Form[h[1]];
                if(level==3) {
                    for(int r=0;r<terminal.width;r++)
                        if(terminal.Add(0,r)>=0) curr.w[r]=new long[curr.ncol];
                }
                for(int j=0;j<h[1];j++) {
                    int[] row=Numbers(file);
                    if(level==3) {
                        long[] v=new long[terminal.width];
                        int p=0;
                        for(int r=1;r<v.Length;r++) if(curr.w[r]!=null) {
                            Ensure(row[p]>=0 && row[p]<=1000000000,"base coefficient");
                            v[r]=row[p++];
                        }
                        Ensure(p==row.Length,"base width");
                        long cap=0;
                        foreach(string s in terminal.states) {
                            long y=0;
                            foreach(char r in s) y+=v[r];
                            if(y>cap)cap=y;
                        }
                        Ensure(cap>0,"null base direction");
                        peakCap=Math.Max(peakCap,cap);
                        for(int r=1;r<v.Length;r++) if(curr.w[r]!=null) {
                            long product=v[r]*Bound;
                            peakBase=Math.Max(peakBase,product);
                            curr.w[r][j]=product/cap;
                        }
                    } else {
                        int w=db[level-1].ncol;
                        Ensure(row.Length>=3 && row[0]>0 && row[0]<=2*w && row.Length==1+2*row[0],"form width");
                        var f=new Form();
                        var a=new List<int>();var b=new List<int>();
                        var alpha=new List<long>();var beta=new List<long>();
                        for(int i=1;i<row.Length;i+=2) {
                            int z=row[i];long q=row[i+1];
                            Ensure(z>=0 && z<2*w && q>0 && q<=10000000,"form entry");
                            if(z>=w){b.Add(z-w);beta.Add(q);f.mixed+=q;}
                            else {a.Add(z);alpha.Add(q);f.pure+=q;}
                        }
                        f.norm=2*(f.pure+f.mixed);
                        Ensure(f.norm<=30000000,"denominator");
                        peakNorm=Math.Max(peakNorm,f.norm);
                        f.col0=a.ToArray(); f.col1=b.ToArray();
                        f.factor0=alpha.ToArray(); f.factor1=beta.ToArray();
                        curr.forms[j]=f;
                    }
                }
            }
            Ensure(file.ReadToEnd().Trim().Length==0,"trailing data");
        }
        Console.WriteLine("max_base_product={0} max_base_cap={1} max_denominator={2}",
                          peakBase,peakCap,peakNorm);
    }
    // Three distinct budgets. The factor two for the middle answer
    // is introduced here, not in the parsed coefficient table.
    struct Cost {
        public long z,o,t;
        public long Sum {get {return z+o+t;}}
        public Cost(Form f, long[][] w, Split s) {
            z=o=t=0;
            for(int i=0;i<f.col0.Length;i++) {
                int j=f.col0[i];
                z+=f.factor0[i]*w[s.Zero][j];
                t+=f.factor0[i]*w[s.Two][j];
            }
            for(int i=0;i<f.col1.Length;i++) {
                int j=f.col1[i];
                o+=2*f.factor1[i]*(w[s.OneL][j]+w[s.OneR][j]);
            }
        }
    }
    static bool SingleStepOK(long[][] w, Split s) {
        long[] a=w[s.OneL],b=w[s.OneR];
        if(a==null||b==null||w[s.Zero]==null||w[s.Two]==null)return false;
        for(int j=a.Length-1;j>=0;j--) if(a[j]+b[j]>Bound)return false;
        return true;
    }
    static void Lift(int k) {
        Stage layer=db[k];long[][] prev=db[k-1].w;
        layer.w[0]=new long[layer.ncol];
        long kept=0,seen=0;
        int count=0;
        for(int r=1;r<Size;r++) {
            if(right[r]>MaxShort || left[r]>(1<<k)||mass[r]>three[k])continue;
            // No in-layer monotonicity or published single bounds.
            var viable=new List<Split>();
            foreach(Split s in Cartesian(r)) {
                seen++;
                if(SingleStepOK(prev,s))viable.Add(s);
            }
            if(viable.Count==0)continue;
            count++;
            kept+=viable.Count;
            layer.choices[r]=viable.ToArray();
            long[] weights=new long[layer.ncol];
            for(int j=0;j<weights.Length;j++) {
                long best=long.MaxValue;
                foreach(Split s in layer.choices[r]) {
                    long val=new Cost(layer.forms[j],prev,s).Sum;
                    if(val<best)best=val;
                    if(val>layer.biggest)layer.biggest=val;
                }
                weights[j]=best/layer.forms[j].norm;
                Ensure(weights[j]>=0 && weights[j]<=Bound,"normalization");
            }
            layer.w[r]=weights;
        }
        Console.WriteLine("k={0} shapes={1} local_sizes={2} retained_directed={3} max_numerator={4}",
                          k,count,seen,kept,layer.biggest);
    }

    // Exactly one more step above the complete 3-test catalogue. Both
    // orientations and every unit edge produced in each child are included.
    static bool Four(string batch,int pos,int z,int o,int t) {
        if(pos==batch.Length)return true;
        foreach(var s in db[4].choices[batch[pos]]) {
            int n0=terminal.Add(z,s.Zero);
            if(n0==-1)continue;
            int n2=terminal.Add(t,s.Two);
            if(n2==-1)continue;
            int n1=terminal.Add(terminal.Add(o,s.OneR),s.OneL);
            if(n1!=-1 && Four(batch,pos+1,n0,n1,n2))return true;
        }
        return false;
    }

    // Above 4 tests, use a meet-in-the-middle search. A table entry
    // represents 1 or 2 directed choices, with their three exact costs.
    struct Option {
        public Split cut;
        public Cost cost;
        public long sum;
    }
    struct Entry {
        public Cost cost;
        public Split first,second;
        public int link;
    }
    static int ByCost(Option x,Option y) {return x.sum.CompareTo(y.sum);}
    static int ByArea(char a,char b) {
        int diff=mass[b]-mass[a];
        return diff!=0 ? diff : a-b;
    }
    sealed class Join {
        Stage st;
        int h, len, at;
        long[][] w;
        long limit0,limit1,full,delta,step;
        Option[][] sets;
        long[] rest;
        Split[] plan;
        Dictionary<int,int> startIndex=new Dictionary<int,int>();
        List<Entry> tail=new List<Entry>();

        public bool AllFail(int k,string state,int column) {
            st=db[k]; h=k-1; w=db[h].w;
            len=state.Length;
            Form f=st.forms[column];
            limit0=Bound*f.pure;
            limit1=2*Bound*f.mixed;
            full=limit0+limit1+limit0;
            sets=new Option[len][];
            rest=new long[len+1];
            plan=new Split[len];
            for(int u=len-1;u>=0;u--) {
                Split[] raw=st.choices[state[u]];
                var list=new Option[raw.Length];
                for(int j=0;j<raw.Length;j++) {
                    Cost cost=new Cost(f,w,raw[j]);
                    list[j]=new Option{cut=raw[j],cost=cost,sum=cost.Sum};
                }
                Array.Sort(list,ByCost);
                sets[u]=list;
                rest[u]=rest[u+1]+list[0].sum;
            }
            // Necessary for any viable joint test, before any rounding.
            if(rest[0]>full)return true;
            delta=full-rest[0];
            step=Math.Max(delta+1,limit0/512+1);
            at=len>=4?len-2:len-1;
            long cap=full-(rest[0]-rest[at]);
            foreach(Option u in sets[at]) {
                if(u.sum>cap)break;
                if(at==len-1) Save(u,default(Option));
                else foreach(Option v in sets[at+1]) {
                    if(u.sum+v.sum>cap)break;
                    Save(u,v);
                }
            }
            return Prefix(0,0,0,0);
        }
        void Save(Option u,Option v) {
            Cost c=u.cost;
            c.z+=v.cost.z; c.o+=v.cost.o; c.t+=v.cost.t;
            if(c.z>limit0 || c.t>limit0 || c.o>limit1)return;
            int key=(int)((c.z/step)*512+c.t/step);
            int prior;
            if(!startIndex.TryGetValue(key,out prior))prior=-1;
            startIndex[key]=tail.Count;
            tail.Add(new Entry{first=u.cut,second=v.cut,cost=c,link=prior});
        }
        bool Prefix(int i,long z,long o,long t) {
            if(i==at)return Match(limit0-z,limit1-o,limit0-t);
            long cap=full-(z+o+t)-rest[i+1];
            foreach(Option u in sets[i]) {
                if(u.sum>cap)break;
                long a=z+u.cost.z, b=o+u.cost.o, c=t+u.cost.t;
                if(a>limit0 || b>limit1 || c>limit0)continue;
                plan[i]=u.cut;
                if(!Prefix(i+1,a,b,c))return false;
            }
            return true;
        }
        bool Match(long a,long b,long c) {
            // Each unused budget >= 0, and the sum of unused budgets <= delta.
            // Thus tail.z lies in [a-delta,a], likewise for tail.t.
            // The bucket width exceeds delta: at most two indices per axis.
            int x=(int)(a/step),y=(int)(c/step);
            for(int r=x;r>=0 && r>=x-1;r--)for(int s=y;s>=0 && s>=y-1;s--) {
                int loc;
                if(!startIndex.TryGetValue(512*r+s,out loc))continue;
                while(loc!=-1) {
                    var cell=tail[loc];loc=cell.link;
                    if(cell.cost.z>a || cell.cost.o>b || cell.cost.t>c)continue;
                    plan[at]=cell.first;
                    if(at+1<len)plan[at+1]=cell.second;
                    if(!CheckTriple())return false;
                }
            }
            return true;
        }
        bool CheckTriple() {
            st.tested++;
            long a=0,b=0;
            for(int j=db[h].ncol-1;j>=0;j--) {
                long z=0,o=0,t=0;
                for(int i=0;i<len;i++) {
                    Split s=plan[i];
                    z+=w[s.Zero][j];
                    o+=w[s.OneL][j]+w[s.OneR][j];
                    t+=w[s.Two][j];
                }
                if(o>Bound || z>Bound || t>Bound)return true;
                if(z>a)a=z;
                if(t>b)b=t;
            }
            st.passed++;
            // Child order can only change running time.
            int first=a>=b?0:2;
            return Reject(h,Sub(first)) || Reject(h,Sub(2-first)) || Reject(h,Sub(1));
        }
        int[] Sub(int response) {
            var g=new int[response==1?2*len:len];
            for(int i=0;i<len;i++) {
                if(response==0)g[i]=plan[i].Zero;
                else if(response==2)g[i]=plan[i].Two;
                else {g[i]=plan[i].OneL;g[len+i]=plan[i].OneR;}
            }
            return g;
        }
    }

    // "false" is undetermined. All decisive cache entries are entered only
    // after a completed proof, and the key preserves every multiplicity.
    static bool Reject(int k,params int[] parts) {
        var st=db[k];
        st.calls++;
        int size=0, edges=0;
        foreach(int r in parts) {
            if(st.w[r]==null)return true;
            edges+=mass[r];
            if(r>1)size++;
        }
        if(edges>three[k])return true;
        if(size<2)return false;
        // Prove impossibility on a subgraph, retaining no isolated unit edges.
        char[] shape=new char[size];int p=0;
        foreach(int r in parts)if(r>1)shape[p++]=(char)r;
        Array.Sort(shape,ByArea);
        string key=new string(shape);
        bool known;
        if(st.cache.TryGetValue(key,out known))return known;
        int col=0;long max=-1;
        for(int j=0;j<st.ncol;j++) {
            long s=0;
            foreach(char r in shape)s+=st.w[r][j];
            if(s>max){max=s;col=j;}
        }
        bool no=max>Bound;
        if(!no && size<=8) {
            st.expanded++;
            if(k==4)no=!Four(key,0,0,0,0);
            else no=new Join().AllFail(k,key,col);
        }
        if(no)st.eliminated++;
        st.cache.Add(key,no);
        return no;
    }
    // These are goals, never assumed facts. Prove a whole stage *before*
    // changing any single-rectangle status in it.
    static readonly string[] goals={
        "", "", "", "", "", "",
        "51x5 43x7 39x8 34x10 32x11 30x12 26x14 23x16",
        "110x5 105x6 98x7 92x8 88x9 83x10 78x11 74x12 70x13 67x14 64x15 "+
        "61x16 59x17 56x18 54x19 46x23 44x24 42x25 41x26 39x27 38x28 37x29",
        "77x40 75x41 72x43 70x44 69x45 67x46 66x47 65x48 64x49 62x50 61x51 "+
        "60x52 59x53 58x54 57x55"
    };
    static void ProveGoals(int k) {
        Stage st=db[k];
        List<int> done=new List<int>();
        int count=0;
        foreach(string name in goals[k].Split(' ')) {
            var nums=Array.ConvertAll(name.Split('x'),int.Parse);
            int r=Id(nums[0],nums[1]);
            if(st.w[r]!=null) foreach(Split s in st.choices[r]) {
                count++;
                if(!Reject(k-1,s.OneL,s.OneR))
                    throw new Exception("open auxiliary "+name+" in "+k);
            }
            done.Add(r);
        }
        foreach(int r in done)
            for(int i=left[r];i<=MaxSide;i++)st.w[Id(i,right[r])]=null;
        Console.WriteLine("k={0} proved_goals={1} directed_obligations={2}",k,done.Count,count);
    }

    // No complement or transpose quotient. Count all (i,j) and the directed
    // Cartesian products of the two legal option lists at the next test.
    static bool AtNine(int N, int M, string prefix) {
        Ensure(1<=M && M<=MaxShort && M<=N && N<=MaxSide,"root outside shared table");
        int total=0, valid=0, hard=0, open=0, distinct=0;
        long combinations=0,passed=0;
        var seen=new HashSet<string>();
        Stage prev=db[8];
        var w=db[7].w;
        using(var trace=new StreamWriter(prefix+".states"))
        using(var table=new StreamWriter(prefix+".csv")) {
            table.WriteLine("takeA,takeB,reason,directed_stage8,stage7_obligations");
            for(int i=0;i<=N;i++)for(int j=0;j<=M;j++) {
                total++;
                var u=new Split(N,M,i,j);
                string reason=null;
                if(prev.w[u.Zero]==null)reason="answer0";
                else if(prev.w[u.Two]==null)reason="answer2";
                else if(prev.w[u.OneL]==null || prev.w[u.OneR]==null)reason="answer1-part";
                int pairs=0,obligations=0;
                if(reason==null) {
                    valid++;
                    Ensure(u.OneL>0 && u.OneR>0,"root zero");
                    var X=prev.choices[u.OneL];var Y=prev.choices[u.OneR];
                    foreach(Split x in X) foreach(Split y in Y) {
                        pairs++;
                        int t=db[7].ncol-1;
                        for(;t>=0;t--) {
                            if(w[x.Zero][t]+w[y.Zero][t]>Bound ||
                               w[x.Two][t]+w[y.Two][t]>Bound ||
                               w[x.OneL][t]+w[x.OneR][t]+w[y.OneL][t]+w[y.OneR][t]>Bound)break;
                        }
                        if(t>=0)continue;
                        obligations++;
                        int[] g={x.OneL,y.OneL,x.OneR,y.OneR};
                        Array.Sort(g);
                        if(seen.Add(String.Join(",",g)))distinct++;
                        trace.Write("{0},{1}",i,j);
                        foreach(int r in g)trace.Write(",{0}",128*left[r]+right[r]);
                        trace.WriteLine();
                        if(!Reject(7,g)) {
                            open++;
                            Console.WriteLine("OPEN at "+i+","+j+" for "+String.Join(",",g));
                        }
                    }
                    Ensure(pairs==(long)X.Length*Y.Length,"stage 8 coverage");
                    if(obligations>0)hard++;
                    reason=obligations==0?"stage8-weight":"stage7";
                    combinations+=pairs;passed+=obligations;
                }
                table.WriteLine("{0},{1},{2},{3},{4}",i,j,reason,pairs,obligations);
                if(valid>0 && valid%100==0 && pairs>0)
                    Console.WriteLine("progress directed first cuts after filter: "+valid);
            }
        }
        Console.WriteLine("first={0} after_single={1} need_depth7={2} unresolved={3}",
                          total,valid,hard,open);
        Console.WriteLine("directed_products={0} passed={1} distinct_depth7={2}",
                          combinations,passed,distinct);
        return total==(N+1)*(M+1) && open==0;
    }
    static int Main(string[] args) {
        try {
            Ensure(args.Length>=4 && args.Length%3==1,"Usage: Directed.exe coeff.txt A B prefix [A B prefix ...]");
            System.Threading.Thread.CurrentThread.CurrentCulture=CultureInfo.InvariantCulture;
            // Audit builds must really check arithmetic, including casts.
            bool caught=false;
            try {int large=int.MaxValue;int unused=large+args.Length;Console.WriteLine(unused);}
            catch(OverflowException){caught=true;}
            Ensure(caught,"compile with /checked+");
            Console.WriteLine("CLR {0}, checked arithmetic, process {1}-bit",Environment.Version,IntPtr.Size*8);
            for(int i=1;i<=MaxSide;i++)for(int j=1;j<=i;j++){
                int r=Id(i,j);Ensure(left[r]==0,"shape alias");
                left[r]=i;right[r]=j;mass[r]=i*j;
            }
            for(int k=3;k<=8;k++)db[k]=new Stage();
            terminal=Exact();
            Load(args[0]);
            for(int k=4;k<=8;k++) {
                Lift(k);
                if(k>=6)ProveGoals(k);
            }
            for(int index=1;index<args.Length;index+=3) {
                int a=int.Parse(args[index],NumberStyles.None);
                int b=int.Parse(args[index+1],NumberStyles.None);
                if(!AtNine(a,b,args[index+2])) {
                    Console.Error.WriteLine("UNRESOLVED");
                    return 1;
                }
                Console.WriteLine("PASS K({0},{1}) > 9",a,b);
            }
            for(int k=4;k<=7;k++) {
                var st=db[k];
                Console.WriteLine("k={0} calls={1} unique={2} expanded={3} joined={4} passed={5} rejected={6}",
                                  k,st.calls,st.cache.Count,st.expanded,st.tested,st.passed,st.eliminated);
            }
            return 0;
        } catch(Exception e) {
            Console.Error.WriteLine("AUDIT ABORT: "+e.ToString());
            return 2;
        }
    }
}
