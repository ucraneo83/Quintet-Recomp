# mk.py <variant>: links a launcher with a clipping detector; sources in the project stay untouched
import os,re,shlex,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
Q=os.path.expanduser('~/quintet'); V=sys.argv[1]; only=sys.argv[2:] or ['soulblazerecomp','babel','tnrecomp']
def one(x):
    b=f'{Q}/{x}/build-rc'; o=f'{Q}/clipchk/{V}/{x}'; os.makedirs(o,exist_ok=True); I=f'{Q}/{x}/recomp-ui/src/third_party/imgui'
    exe=[f for f in os.listdir(b) if f.endswith('ecomp') and os.path.isfile(f'{b}/{f}')][0]
    cmds=subprocess.run(['ninja','-t','commands',exe],cwd=b,capture_output=True,text=True).stdout.splitlines()
    a=open(I+'/imgui.cpp').read(); w=open(I+'/imgui_widgets.cpp').read()
    chk='''
#include <set>
#include <string>
#include <vector>
struct ClipR{ImRect r;std::string t;bool btn;};
void clipchk_log(const char* k,ImGuiWindow* w,const char* t,ImRect r,float need){ static std::set<std::string> seen; static int fr=-1; int f=ImGui::GetFrameCount(); if(f/10!=fr){fr=f/10;seen.clear();}
 const char* e=t?ImGui::FindRenderedTextEnd(t):t; std::string T=t?std::string(t,e):""; for(char&c:T) if(c=='\\n')c='|'; char b[700]; snprintf(b,sizeof b,"[clip] %s win=%.60s text=%.80s have=%.0f need=%.0f at=%.0f,%.0f",k,w->Name,T.c_str(),r.GetWidth(),need,r.Min.x,r.Min.y); if(seen.insert(b).second) fprintf(stderr,"%s\\n",b);}
void clipchk_rec(ImGuiWindow* w,ImRect r,const char* t,bool btn){ static int fr=-1; static std::vector<std::pair<ImGuiWindow*,ClipR>> L; int f=ImGui::GetFrameCount(); if(f!=fr){fr=f;L.clear();}
 for(auto&p:L) if(p.first==w){ ImRect q=p.second.r; q.ClipWith(r); if(q.Min.x+2<q.Max.x&&q.Min.y+2<q.Max.y&&(btn||p.second.btn)) clipchk_log("OVERLAP",w,(p.second.t+" <> "+std::string(t,ImGui::FindRenderedTextEnd(t))).c_str(),r,q.GetWidth()); }
 L.push_back({w,{r,std::string(t,ImGui::FindRenderedTextEnd(t)),btn}}); if(r.Max.x>w->ClipRect.Max.x+1.0f&&r.Min.x<w->ClipRect.Max.x) clipchk_log(btn?"BUTTON-OUT":"TEXT-OUT",w,t,r,r.Max.x-w->ClipRect.Max.x);
 if((w->Flags&ImGuiWindowFlags_NoScrollbar)&&r.Max.y>w->ClipRect.Max.y+1.0f) clipchk_log("BELOW",w,t,r,r.Max.y-w->ClipRect.Max.y); }
'''
    k='void ImGui::RenderTextClippedEx('; assert a.count(k)==1; a=a.replace(k,chk+k)
    k='    // Align whole block. We should defer'; assert a.count(k)==1
    a=a.replace(k,'    { float have=(clip_rect?ImMin(clip_rect->Max.x,pos_max.x):pos_max.x)-pos.x; if(g_clip_on()&&text_size.x>have+0.6f) clipchk_log(text_size.x>(clip_rect?clip_rect->GetWidth():have)+0.6f?"CUT":"TIGHT",GImGui->CurrentWindow,text,ImRect(pos_min,pos_max),text_size.x); }\n'+k)
    a=a.replace(chk,'\nstatic bool g_clip_on(){return true;}\n'+chk)
    dec='\nvoid clipchk_rec(ImGuiWindow* w,ImRect r,const char* t,bool btn);\n'
    k='bool ImGui::ButtonEx('; assert w.count(k)==1; w=w.replace(k,dec+k)
    k='    const ImRect bb(pos, pos + size);\n    ItemSize(size, style.FramePadding.y);\n    if (!ItemAdd(bb, id))\n        return false;\n\n    bool hovered, held;\n    bool pressed = ButtonBehavior(bb, id, &hovered, &held, flags);\n\n    // Render\n    const ImU32 col = GetColorU32((held && hovered) ? ImGuiCol_ButtonActive'
    assert w.count(k)==1,w.count(k); w=w.replace(k,k.replace('    bool hovered, held;','    clipchk_rec(window,bb,label,true);\n    bool hovered, held;'))
    i=w.index('void ImGui::TextEx('); w=w[:i]+dec+w[i:]; i=w.index('void ImGui::TextEx('); j=w.index('\n}\n',i); body=w[i:j]; n=len(re.findall(r'if \(!ItemAdd\(bb, 0\)\)\n\s+return;',body)); assert n>=1,n
    body=re.sub(r'(if \(!ItemAdd\(bb, 0\)\)\n\s+return;)',r'\1\n clipchk_rec(window,bb,std::string(text,text_end).c_str(),false);',body); w='#include <string>\n'+w[:i]+body+w[j:]
    open(o+'/imgui.cpp','w').write(a); open(o+'/imgui_widgets.cpp','w').write(w)
    link=cmds[-1]; link=re.sub(r'-Wl,--dependency-file=\S+','',link)
    for n in ('imgui.cpp','imgui_widgets.cpp','launcher_imgui.cpp','launcher_platform_sdl2.c','launcher_debug.c'):
        c=[y for y in cmds if re.search(r'-c \S*/'+re.escape(n)+r'(\s|$)',y)]
        if not c: print(x,'no command for',n); continue
        c=c[0]; src=re.search(r'-c (\S+)',c)[1]; obj=re.search(r'-o (\S+)',c)[1]; mine=f'{o}/{n}.o'
        s=f'{o}/{n}' if n.startswith('imgui') else src
        if n.startswith('launcher_'):
            t=open(src).read(); 
            if n=='launcher_platform_sdl2.c' and 'LNG_TEST_HIDDEN' not in t: t=t.replace('SDL_WINDOW_OPENGL | SDL_WINDOW_RESIZABLE','(getenv("LNG_TEST_HIDDEN")?SDL_WINDOW_HIDDEN:0) | SDL_WINDOW_OPENGL | SDL_WINDOW_RESIZABLE',1)
            s=f'{o}/{n}'; open(s,'w').write(t)
        c=c.replace(f'-c {src}',f'-I{I} -I{os.path.dirname(src)} -c {s}').replace(f'-o {obj}',f'-o {mine}'); c=re.sub(r'-MD -MT \S+ -MF \S+','',c).replace('-O3','-O1')
        old=f"{Q}/clipchk/before/{x}/{n}.o"
        if n!="launcher_imgui.cpp" and V!="before" and os.path.exists(old): c=f"cp {old} {mine}"
        r=subprocess.run(c,shell=True,cwd=b,capture_output=True,text=True)
        if r.returncode: return x+' '+n+' FAILED\n'+r.stderr[:1500]
        assert link.count(obj)==1,(obj,link.count(obj)); link=link.replace(obj,mine)
    link=re.sub(r'-o '+re.escape(exe)+r'(\s)',f'-o {o}/{exe}\\1',link)
    link=link.split(' && ')[1] if link.startswith(': && ') else link
    r=subprocess.run(link,shell=True,cwd=b,capture_output=True,text=True)
    if r.returncode: return x+' link FAILED\n'+r.stderr[:1500]
    subprocess.run(f'cp -r {b}/assets {o}/ 2>/dev/null; cp -r {b}/mods {o}/ 2>/dev/null; cp -r {b}/i18n {o}/ 2>/dev/null',shell=True)
    return x+' ok '+exe
with ThreadPoolExecutor(3) as p:
    for r in p.map(one,only): print(r,flush=True)
