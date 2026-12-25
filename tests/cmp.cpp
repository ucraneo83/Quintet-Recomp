// usage: cmp A.sfc B.sfc nameA nameB : raw byte runs + address-independent code overlap (traced code of A found in B)
#include <bits/stdc++.h>
using namespace std; typedef uint8_t u8; typedef uint32_t u32; typedef uint64_t u64;
struct Rom{vector<u8> b;bool hi;u32 vec(int o){int h=(hi?0xffc0:0x7fc0)+o;return b[h]|b[h+1]<<8;}
 int off(u32 p){int k=p>>16,a=p&0xffff;long o; if(k==0x7e||k==0x7f)return -1;
  if(hi){ if(!((k&0x40)||a>=0x8000))return -1; o=((k&0x3f)<<16)|a;} else { if(a<0x8000)return -1; o=((k&0x7f)<<15)|(a&0x7fff);}
  return o<(long)b.size()?o:-1;}};
Rom load(const char*f){ifstream i(f,ios::binary);Rom r;r.b.assign(istreambuf_iterator<char>(i),{});if(r.b.size()%1024==512)r.b.erase(r.b.begin(),r.b.begin()+512);
 auto ok=[&](int h){return (r.b[h+0x1c]^r.b[h+0x1e])==255&&(r.b[h+0x1d]^r.b[h+0x1f])==255;};r.hi=!ok(0x7fc0)&&ok(0xffc0);return r;}
// lengths: 'm'/'x' immediate variants encoded as 12/13
int L[256];void initL(){const char*t=
"2222222212131334""2222222212131334" ;(void)t;
 for(int i=0;i<256;i++){int lo=i&15,hi=i>>4;int n;
  switch(lo){case 0:n=(hi&1)?2:(hi==0?2:hi==2?3:hi==4?1:hi==6?1:hi==8?2:13);break;
   case 1:case 3:case 5:case 6:case 7:n=2;break;
   case 2:n=(hi&1)?2:(hi==0?2:hi==2?4:hi==4?2:hi==6?3:hi==8?3:hi==0xa?13:2);break;
   case 4:n=(i==0x44||i==0x54)?3:(i==0xf4?3:2);break;
   case 8:n=1;break;case 9:n=(hi&1)?3:12;break;case 10:case 11:n=1;break;
   case 12:n=(i==0x5c)?4:3;break;case 13:case 14:n=3;break;default:n=4;}
  L[i]=n;}
 L[0x82]=3;L[0x62]=3;}
int len(u8 op,bool m,bool x){int n=L[op];return n==12?(m?2:3):n==13?(x?2:3):n;}
struct Ins{u8 op;bool m,x;};
map<int,Ins> trace(Rom&r){map<int,Ins> T;struct S{u32 pc;bool m,x;vector<int> st;};deque<S> q;set<u32> seen;
 auto add=[&](u32 pc,bool m,bool x,vector<int> st={}){if(r.off(pc)<0)return;if(seen.insert(pc).second)q.push_back({pc,m,x,st});};
 for(int o:{0x3c})add(r.vec(o),1,1);for(int o:{0x24,0x26,0x2a,0x2e})if(r.vec(o)>=0x8000&&r.vec(o)!=0xffff)add(r.vec(o),0,0);
 while(!q.empty()){S s=q.front();q.pop_front();u32 pc=s.pc;
  for(;;){int o=r.off(pc);if(o<0||o+4>(int)r.b.size()||T.count(o))break;u8 op=r.b[o];if(op==0||op==0x42||op==0xdb||op==0xff&&r.b[o+1]==0xff)break;
   T[o]={op,s.m,s.x};int n=len(op,s.m,s.x);u32 bk=pc&0xff0000;u32 nx=bk|((pc+n)&0xffff);int a=r.b[o+1]|r.b[o+2]<<8;
   if(op==0xc2){if(r.b[o+1]&0x20)s.m=0;if(r.b[o+1]&0x10)s.x=0;}
   if(op==0xe2){if(r.b[o+1]&0x20)s.m=1;if(r.b[o+1]&0x10)s.x=1;}
   if(op==0x08)s.st.push_back(s.m*2+s.x);if(op==0x28&&s.st.size()){int v=s.st.back();s.st.pop_back();s.m=v>>1;s.x=v&1;}
   if((op&0x1f)==0x10)add(bk|((pc+2+(int8_t)r.b[o+1])&0xffff),s.m,s.x,s.st);
   if(op==0x80){pc=bk|((pc+2+(int8_t)r.b[o+1])&0xffff);continue;}
   if(op==0x82){pc=bk|((pc+3+a)&0xffff);continue;}
   if(op==0x4c){pc=bk|a;continue;} if(op==0x5c){pc=a|r.b[o+3]<<16;continue;}
   if(op==0x20)add(bk|a,s.m,s.x);if(op==0x22)add(a|r.b[o+3]<<16,s.m,s.x);
   if(op==0x7c||op==0xfc){int mn=0x10000;for(int i=0;i<256&&a+2*i<mn;i++){int t=r.off(bk|(u32)(a+2*i));if(t<0||t+1>=(int)r.b.size())break;int v=r.b[t]|r.b[t+1]<<8;if(r.off(bk|v)<0)break;if(v>a)mn=min(mn,v);add(bk|v,s.m,s.x);}if(op==0x7c)break;}
   if(op==0x02){break;}
   if(op==0x60||op==0x6b||op==0x40||op==0x6c||op==0xdc)break;pc=nx;}
 }return T;}
const int N=12;
u64 mix(u64 h,u64 v){h^=v+0x9e3779b97f4a7c15ULL+(h<<6)+(h>>2);return h*0xff51afd7ed558ccdULL;}
bool win(Rom&r,int o,bool m,bool x,u64&h,map<int,Ins>*T=nullptr,vector<int>*at=nullptr){h=7;bitset<256> d;int c=0;
 for(int i=0;i<N;i++){if(o+4>(int)r.b.size())return false;if(T&&!T->count(o))return false;u8 op=r.b[o];if(at)at->push_back(o);if(!d[op]){d[op]=1;c++;}
  h=mix(h,op);if(op==0xc2||op==0xe2){u8 v=r.b[o+1];h=mix(h,v);if(v&0x20)m=op==0xe2;if(v&0x10)x=op==0xe2;}o+=len(op,m,x);}return c>=6;}
int main(int c,char**v){initL();Rom A=load(v[1]),B=load(v[2]);string na=v[3],nb=v[4];ostringstream out;
 {const int K=16;auto H=[&](Rom&r,int i){u64 p,q;memcpy(&p,&r.b[i],8);memcpy(&q,&r.b[i+8],8);return mix(mix(1,p),q);};
  unordered_map<u64,int> D;D.reserve(B.b.size()*2);for(int i=0;i+K<=(int)B.b.size();i++)D.emplace(H(B,i),i);
  vector<array<int,3>> M;long tot=0;for(int i=0;i+K<=(int)A.b.size();){bitset<256>s;for(int k=0;k<K;k++)s[A.b[i+k]]=1;auto it=s.count()>=9?D.find(H(A,i)):D.end();if(it==D.end()){i++;continue;}
   int j=it->second,n=0;while(i+n<(int)A.b.size()&&j+n<(int)B.b.size()&&A.b[i+n]==B.b[j+n])n++;if(n<K){i++;continue;}M.push_back({n,i,j});tot+=n;i+=n;}
  sort(M.rbegin(),M.rend());out<<"\n=== "<<na<<" vs "<<nb<<": identical bytes "<<tot<<" in "<<M.size()<<" runs; top:";for(int i=0;i<(int)min<size_t>(6,M.size());i++)out<<hex<<" ["<<M[i][1]<<"/"<<M[i][2]<<dec<<" len "<<M[i][0]<<"]";out<<"\n";}
 auto T=trace(A);vector<pair<u64,int>> W;W.reserve(B.b.size()*2);for(int o=0;o+40<(int)B.b.size();o++)for(int s=0;s<4;s++){u64 h;if(win(B,o,s&2,s&1,h))W.push_back({h,o});}
 sort(W.begin(),W.end());set<int> cov;map<int,int> first;
 for(auto&[o,I]:T){u64 h;vector<int> at;if(!win(A,o,I.m,I.x,h,&T,&at))continue;auto it=lower_bound(W.begin(),W.end(),make_pair(h,-1));if(it!=W.end()&&it->first==h){cov.insert(at.begin(),at.end());first[o]=it->second;}}
 out<<"  code: "<<T.size()<<" traced instructions in "<<na<<", "<<cov.size()<<" ("<<fixed<<setprecision(1)<<100.0*cov.size()/max<size_t>(1,T.size())<<"%) found in "<<nb<<"\n";
 vector<array<int,4>> R;int st=-1,cnt=0,last=0;auto it=T.begin();for(;it!=T.end();++it){if(cov.count(it->first)){if(st<0){st=it->first;cnt=0;}cnt++;last=it->first;}else if(st>=0){R.push_back({cnt,st,last,first.count(st)?first[st]:-1});st=-1;}}
 if(st>=0)R.push_back({cnt,st,last,first.count(st)?first[st]:-1});
 sort(R.rbegin(),R.rend());out<<"  longest shared routines (instrs, A offset..end -> B offset):";for(int i=0;i<(int)min<size_t>(12,R.size());i++)out<<hex<<"\n    "<<dec<<R[i][0]<<hex<<"  "<<R[i][1]<<".."<<R[i][2]<<" -> "<<R[i][3]<<dec;out<<"\n";
 cout<<out.str();}
