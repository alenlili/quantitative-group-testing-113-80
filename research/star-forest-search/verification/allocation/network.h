#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>
#include <cstdlib>
using namespace std;
using I=int64_t;
using V=vector<I>;
struct Network{
    struct Edge{int to,back; I cap;};
    vector<vector<Edge>> A;
    vector<int> level,q,cur;
    int n;
    void clear(int size){
        n=size;A.resize(n);for(auto& v:A)v.clear();
        level.resize(n);q.resize(n);cur.resize(n);
    }
    void add(int u,int v,I c){
        if(c<0)exit(4);
        if(c){
            A[u].push_back({v,int(A[v].size()),c});
            A[v].push_back({u,int(A[u].size()-1),0});
        }
    }
    I send(int v,I f){
        if(v==n-1)return f;
        I used=0;
        for(int &j=cur[v];j<int(A[v].size());++j){
            Edge &e=A[v][j];
            if(e.cap && level[e.to]==level[v]+1){
                I x=send(e.to,min(f-used,e.cap));
                e.cap-=x;A[e.to][e.back].cap+=x;
                used+=x;if(used==f)break;
            }
        }
        return used;
    }
    bool full(I demand){
        while(demand){
            fill(level.begin(),level.end(),-1);
            q[0]=0;level[0]=0;int t=1;
            for(int i=0;i<t;i++)for(const Edge &e:A[q[i]]){
                if(e.cap && level[e.to]<0){level[e.to]=level[q[i]]+1;q[t++]=e.to;}
            }
            if(level[n-1]<0)return false;
            fill(cur.begin(),cur.end(),0);
            demand-=send(0,demand);
        }
        return true;
    }
};
