// Proves that the 25 LEDs of one face can be wired on two layers: finds tracks from every cathode to the left, and one net for all anodes.
// Not a KiCad board: a pattern to copy.  Numbers in mm.   g++ -O2 -o route route.cpp && ./route PITCH TRACK SPACE VIA out.csv
#include <bits/stdc++.h>
using namespace std; typedef double D;
struct S{int layer;D x0,y0,x1,y1,hw;int net;int kind;};            // capsule; kind 0 pad, 1 track, 2 via (both layers)
D G=.03; D X0=-9,X1=5.4,Y0=-4.1,Y1=4.1; int W,H; D tr,sp,vd;
D segd(D px,D py,const S&s){D dx=s.x1-s.x0,dy=s.y1-s.y0,l=dx*dx+dy*dy,t=l>0?((px-s.x0)*dx+(py-s.y0)*dy)/l:0;t=max(0.,min(1.,t));return hypot(px-s.x0-t*dx,py-s.y0-t*dy);}
struct R{D cx,cy,ux,uy,a,b;int net;};                              // rotated rectangle pad on layer 0, half sizes a (along u), b
D rectd(D px,D py,const R&r){D dx=px-r.cx,dy=py-r.cy,u=fabs(dx*r.ux+dy*r.uy)-r.a,v=fabs(-dx*r.uy+dy*r.ux)-r.b;return hypot(max(u,0.),max(v,0.))+min(max(u,v),0.);}
vector<R> pads; vector<vector<S>> trk; int NN;
int main(int c,char**v){
 D p=atof(v[1]);tr=atof(v[2]);sp=atof(v[3]);vd=atof(v[4]); W=(X1-X0)/G+1;H=(Y1-Y0)/G+1;int N=W*H; NN=26; trk.resize(NN);
 D q=sqrt(.5); vector<array<D,2>> cat(25); vector<array<D,2>> an(25);
 for(int i=0;i<5;i++)for(int j=0;j<5;j++){ D u=(i-2)*p,w=(j-2)*p; D ex=q,ey=-q,fx=q,fy=q; D cx=u*ex+w*fx,cy=u*ey+w*fy; bool t=(i+j)%2; D ax=t?fx:ex,ay=t?fy:ey;   // long side along u, or along v
   // cathode towards the side that is nearer to the outside
   D s=((cx*ax+cy*ay)>=0)?1:-1; if(i==2&&j==2)s=-1; D off=.16; int n=i*5+j;
   pads.push_back({cx+s*off*ax,cy+s*off*ay,ax,ay,.07,.08,n}); cat[n]={cx+s*off*ax,cy+s*off*ay}; pads.push_back({cx-s*off*ax,cy-s*off*ay,ax,ay,.07,.08,25}); an[n]={cx-s*off*ax,cy-s*off*ay}; }
 vector<int> hist(2*N,0); auto id=[&](int l,int x,int y){return l*N+y*W+x;};
 auto build=[&](int net,vector<int>&ow,vector<int>&ov,D htr){ // owner of blocking per cell for tracks / vias, -1 free, -2 hard
   ow.assign(2*N,-1); ov.assign(N,-1);
   auto mark=[&](int l,D x,D y,D r,auto dist,int who,bool hard){int a=max(0,(int)((x-r-X0)/G)),b=min(W-1,(int)((x+r-X0)/G)+1),e=max(0,(int)((y-r-Y0)/G)),f=min(H-1,(int)((y+r-Y0)/G)+1);
     for(int yy=e;yy<=f;yy++)for(int xx=a;xx<=b;xx++){D d=dist(X0+xx*G,Y0+yy*G); if(d<sp+htr-1e-6){int&o=ow[id(l,xx,yy)];if(hard)o=-2;else if(o!=-2)o=who;} if(d<sp+vd/2-1e-6){int&o=ov[yy*W+xx];if(hard)o=-2;else if(o!=-2)o=who;}}};
   for(auto&r:pads){ if(r.net==net) continue; mark(0,r.cx,r.cy,.7,[&](D x,D y){return rectd(x,y,r);},r.net,true);}
   for(auto&r:pads){ D rr=.7; int a=max(0,(int)((r.cx-rr-X0)/G)),b=min(W-1,(int)((r.cx+rr-X0)/G)+1),e=max(0,(int)((r.cy-rr-Y0)/G)),f=min(H-1,(int)((r.cy+rr-Y0)/G)+1); for(int yy=e;yy<=f;yy++)for(int xx=a;xx<=b;xx++) if(rectd(X0+xx*G,Y0+yy*G,r)<vd/2+.03) ov[yy*W+xx]=-2;}  // no via in or against any pad
   for(int n=0;n<NN;n++) if(n!=net) for(auto&s:trk[n]) for(int l=0;l<2;l++) if(s.kind==2||s.layer==l) {D mx=(s.x0+s.x1)/2,my=(s.y0+s.y1)/2,r=hypot(s.x1-s.x0,s.y1-s.y0)/2+s.hw+.45; mark(l,mx,my,r,[&](D x,D y){return segd(x,y,s)-s.hw;},n,false);}
 };
 auto route=[&](int net,vector<array<D,2>> src,vector<array<D,2>> dst,bool toport,D w,set<int>&hit)->bool{
   vector<int> ow,ov; build(net,ow,ov,w/2); vector<D> g(2*N,1e18); vector<int> from(2*N,-1); typedef pair<D,int> P; priority_queue<P,vector<P>,greater<P>> Q; vector<char> goal(2*N,0);
   auto cell=[&](D x,D y){return array<int,2>{(int)round((x-X0)/G),(int)round((y-Y0)/G)};};
   for(auto&s:src){auto a=cell(s[0],s[1]);int k=id(0,a[0],a[1]);g[k]=0;Q.push({0,k});}
   for(auto&s:trk[net]) if(s.kind!=0){ for(int l=0;l<2;l++) if(s.kind==2||s.layer==l){auto a=cell(s.x0,s.y0),b=cell(s.x1,s.y1);int m=max(1,max(abs(a[0]-b[0]),abs(a[1]-b[1])));for(int t=0;t<=m;t++){int k=id(l,a[0]+(b[0]-a[0])*t/m,a[1]+(b[1]-a[1])*t/m); if(net==25){g[k]=0;Q.push({0,k});}}}}
   if(!toport) for(auto&s:dst){auto a=cell(s[0],s[1]);goal[id(0,a[0],a[1])]=1;}
   int end=-1; const int dx[8]={1,-1,0,0,1,1,-1,-1},dy[8]={0,0,1,-1,1,-1,1,-1};
   while(!Q.empty()){auto [d,k]=Q.top();Q.pop(); if(d>g[k]+1e-9)continue; int l=k/N,r=k%N,x=r%W,y=r/W; if(toport? x<=1 : goal[k]){end=k;break;}
     for(int m=0;m<8;m++){int nx=x+dx[m],ny=y+dy[m]; if(nx<0||ny<0||nx>=W||ny>=H)continue; int nk=id(l,nx,ny); int o=ow[nk]; if(o==-2)continue; D cst=(m<4?1:1.4142)*G*(1+.15*hist[nk]); if(ny<3||ny>H-4)continue; if(o>=0)cst+=.35; if(g[k]+cst<g[nk]-1e-12){g[nk]=g[k]+cst;from[nk]=k;Q.push({g[nk],nk});}}
     int o=ov[r]; if(o!=-2){int nk=id(1-l,x,y); int o2=ow[nk]; if(o2!=-2){D cst=.6+(o>=0?1.:0)+(o2>=0?.35:0); if(g[k]+cst<g[nk]-1e-12){g[nk]=g[k]+cst;from[nk]=k;Q.push({g[nk],nk});}}}
   }
   if(end<0) return false; vector<int> path; for(int k=end;k>=0;k=from[k])path.push_back(k); reverse(path.begin(),path.end());
   for(int k:path){ if(ow[k]>=0){hit.insert(ow[k]);hist[k]++;} }
   for(size_t a=0;a+1<path.size();){ int l=path[a]/N; if(path[a+1]/N!=l){int r=path[a]%N;D x=X0+(r%W)*G,y=Y0+(r/W)*G; if(ov[r]>=0)hit.insert(ov[r]); trk[net].push_back({0,x,y,x,y,vd/2,net,2});a++;continue;}
     int r0=path[a]%N,r1=path[a+1]%N; int sx=r1%W-r0%W,sy=r1/W-r0/W; size_t b=a+1; while(b+1<path.size()&&path[b+1]/N==l){int q0=path[b]%N,q1=path[b+1]%N; if(q1%W-q0%W!=sx||q1/W-q0/W!=sy)break;b++;}
     int re=path[b]%N; trk[net].push_back({l,X0+(r0%W)*G,Y0+(r0/W)*G,X0+(re%W)*G,Y0+(re/W)*G,w/2,net,1}); a=b; }
   return true; };
 deque<int> todo; todo.push_back(25); vector<int> ord(25); iota(ord.begin(),ord.end(),0); sort(ord.begin(),ord.end(),[&](int a,int b){return hypot(cat[a][0],cat[a][1])<hypot(cat[b][0],cat[b][1]);}); for(int n:ord)todo.push_back(n);
 int it=0; while(!todo.empty()&&it<900){ it++; int n=todo.front();todo.pop_front(); trk[n].clear(); set<int> hit; bool ok=true;
   if(n==25){ // anodes: grow a tree; ends at the right side where the 5 V comes in
     vector<int> o(25); iota(o.begin(),o.end(),0); sort(o.begin(),o.end(),[&](int a,int b){return an[a][0]>an[b][0];}); vector<array<D,2>> done={an[o[0]]}; ok=route(25,done,{{X1-.15,0}},false,.15,hit); 
     for(int k=1;k<25;k++){ ok=route(25,done,{an[o[k]]},false,.12,hit); if(!ok)break; done.push_back(an[o[k]]); } }
   else ok=route(n,{cat[n]},{},true,tr,hit);
   if(!ok){printf("net %d has no way\n",n);return 1;}
   auto s2=[&](const S&a,const S&b){ D m=1e9; int k=max(1,(int)(hypot(a.x1-a.x0,a.y1-a.y0)/.02)); for(int i=0;i<=k;i++) m=min(m,segd(a.x0+(a.x1-a.x0)*i/k,a.y0+(a.y1-a.y0)*i/k,b)); return m-a.hw-b.hw; };
   for(int h=0;h<NN;h++) if(h!=n) for(auto&a:trk[n]) { bool bad=false; for(auto&b:trk[h]) if((a.kind==2||b.kind==2||a.layer==b.layer)&&s2(a,b)<sp-.004){bad=true;break;} if(bad){hit.insert(h);break;} }
   for(int h:hit) if(h!=n){trk[h].clear(); if(find(todo.begin(),todo.end(),h)==todo.end())todo.push_back(h);} }
 int nv=0,nt=0; D len=0; FILE*f=fopen(v[5],"w"); fprintf(f,"net,what,layer,x0,y0,x1,y1,width_or_pad\n");
 for(auto&r:pads){ fprintf(f,"%s,pad,F.Cu,%.3f,%.3f,%.4f,%.4f,%.3f x %.3f\n",r.net==25?"A":("K"+to_string(r.net/5)+to_string(r.net%5)).c_str(),r.cx,r.cy,r.ux,r.uy,2*r.a,2*r.b);}
 for(int n=0;n<NN;n++)for(auto&s:trk[n]){string nm=n==25?"A":"K"+to_string(n/5)+to_string(n%5); if(s.kind==2){nv++;fprintf(f,"%s,via,both,%.3f,%.3f,%.3f,%.3f,%.3f\n",nm.c_str(),s.x0,s.y0,s.x1,s.y1,vd);} else {nt++;len+=hypot(s.x1-s.x0,s.y1-s.y0);fprintf(f,"%s,track,%s,%.3f,%.3f,%.3f,%.3f,%.3f\n",nm.c_str(),s.layer?"B.Cu":"F.Cu",s.x0,s.y0,s.x1,s.y1,2*s.hw);}}
 fclose(f); printf("%s pitch %.2f track %.3f space %.3f via %.2f | turns %d | vias %d tracks %d length %.0f mm\n",todo.empty()?"ROUTED":"NOT FINISHED",p,tr,sp,vd,it,nv,nt,len); return !todo.empty(); }
