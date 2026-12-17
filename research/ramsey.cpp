// c++ -O3 -std=c++17 ramsey.cpp -o ramsey
// Read graph6, one 42-vertex graph per line. Emit row, search nodes, extension count.
#include <iostream>
#include <string>
#include <stdexcept>
#include <cstdint>
using Mask=uint64_t;
constexpr int N=42;
constexpr Mask all=(Mask(1)<<N)-1;
Mask adj[2][N], nodes;
int pop(Mask& s){ int i=__builtin_ctzll(s); s&=s-1; return i; }
// After adding v to a color, collect all remaining vertices that would
// complete a monochromatic four with v and two earlier members of that color.
Mask forbidden(int c,int v,Mask previous){
    Mask around=adj[c][v], s=around&previous, out=0;
    while(s){
        int i=pop(s); Mask common=around&adj[c][i], t=common&s;
        while(t) out|=common&adj[c][pop(t)];
    }
    return out;
}
Mask search(Mask friends,Mask strangers,Mask noFriend,Mask noStranger){
    ++nodes;
    if((noFriend&friends)||(noStranger&strangers)||(noFriend&noStranger)) return 0;
    Mask left=all&~(friends|strangers);
    if(!left) return 1;
    Mask forced=left&(noFriend|noStranger);
    int v=__builtin_ctzll(forced?forced:left);
    Mask b=Mask(1)<<v,total=0;
    if(!(noFriend&b)) total+=search(friends|b,strangers,noFriend|forbidden(1,v,friends),noStranger);
    if(!(noStranger&b)) total+=search(friends,strangers|b,noFriend,noStranger|forbidden(0,v,strangers));
    return total;
}
bool five(int c,Mask candidates,int remaining){
    if(!remaining) return true;
    while(__builtin_popcountll(candidates)>=remaining){
        int v=pop(candidates);
        if(five(c,candidates&adj[c][v],remaining-1)) return true;
    }
    return false;
}
int main(){
    std::string s;int row=0;
    while(std::cin>>s){
        if(s.size()!=145||s[0]!=63+N) throw std::runtime_error("expected graph6 of order 42");
        for(auto& a:adj) for(auto& m:a)m=0;
        int k=0;
        for(int j=1;j<N;j++)for(int i=0;i<j;i++,k++){
            int value=s[1+k/6]-63;
            if(value<0||value>63)throw std::runtime_error("bad graph6 character");
            int c=(value>>(5-k%6))&1;
            adj[c][i]|=Mask(1)<<j;adj[c][j]|=Mask(1)<<i;
        }
        if(five(0,all,5)||five(1,all,5))throw std::runtime_error("invalid input graph");
        nodes=0; Mask count=search(0,0,0,0);
        std::cout<<++row<<','<<nodes<<','<<count<<std::endl;
    }
}
