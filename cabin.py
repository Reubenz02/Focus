import time
import json
import os
import random
import math
from datetime import datetime
import pygame
import struct

pygame.init()
try:
    pygame.mixer.init()
    AUDIO_OK=True
except pygame.error:
    AUDIO_OK=False
W, H, Scale=160,120,4
screen=pygame.display.set_mode((W*Scale,H*Scale))
pygame.display.set_caption("CozyFocus")
canvas=pygame.Surface((W,H))
clock=pygame.time.Clock()
DATA_FILE="data.json"

def save_session(task,mins):
    data=json.load(open(DATA_FILE)) if os.path.exists(DATA_FILE) else []
    data.append({
        "task name": task,
        "minutes":mins,
        "date":datetime.now().strftime("%Y-%m-%d %H:%M")
    })
    json.dump(data,open(DATA_FILE,"w"),indent=4)

def play_chime():
    if not AUDIO_OK:
        return
    for freq in [523,659,783]:
        buf=b"".join(
            struct.pack(
                "<h",
                int(14000*math.exp(-4*(i/44100))*math.sin(2*math.pi*freq*i/44100)),
            )
            for i in range(15000)
        )
        pygame.mixer.Sound(buffer=buf).play()
        pygame.time.delay(200)
def draw_scene(warmth,particles,smoke,remaining_sec,task,done):
    canvas.fill((18,14,22))
    if warmth>0.02:
        glow=pygame.Surface((W,H),pygame.SRCALPHA)
        for r,a in [(70,20),(50,30),(32,45)]:
            pygame.draw.circle(glow,(245,120,45,int(a*warmth)),(80,78),int(r*(0.6+0.4*warmth)))
        canvas.blit(glow,(0,0))
    pygame.draw.rect(canvas,(26,20,28),(0,98,W,22))
    pygame.draw.rect(canvas,(68,42,46),(46,36,68,62))
    for row, y in enumerate(range(36,98,5)):
        off=4 if row%2 else 0
        for x in range(48-off,110,9):
            bx=max(47,x)
            bw=min(8,113-bx)
            if bw>2:
                col=(98,60,62) if (row+x)%3==0 and warmth>0.4 else (54,34,38)
                pygame.draw.rect(canvas,col,(bx,y,bw,4))
    pygame.draw.rect(canvas,(68,42,34),(40,46,80,5))
    pygame.draw.rect(canvas,(14,10,16),(60,62,40,36))
    pygame.draw.rect(canvas,(58,54,64),(42,96,76,4))
    pygame.draw.rect(canvas,(46,28,22),(66,91,29,5))
    pygame.draw.rect(canvas,(34,20,16),(69,88,22,5))
    if warmth>0.02:
        for i in range(int(10*warmth)+2):
            x=68+(i*7)%23
            y=89+(i*3)%5
            col=(248,145,45) if warmth >0.5 and i%2==0 else(180,45,25)
            pygame.draw.rect(canvas,col,(x,y,2,1))
    for p in particles:
        col=(255,250,220) if p[4]>0.7 else(255,255,110) if p[4]>0.45 else(245,145,45) if p[4]>0.2 else(225,75,35)
        pygame.draw.rect(canvas,col,(int(p[0]),int(p[1]),2 if p[4]>0.4 else 1, 2 if p[4]>0.4 else 1))
    for s in smoke:
        sm=pygame.Surface((2,2)),pygame.SRCALPHA
        sm.fill((120,115,130,int(s[3]*140)))
        canvas.blit(sm,(int(s[0]),int(s[1])))
    font=pygame.font.SysFont("couriernew",12,bold=True)
    small=pygame.font.SysFont("couriernew",8,bold=True)
    mins,secs=divmod(max(0,int(remaining_sec)),60)
    t_surf=font.render(f"{mins:02d}:{secs:02d}",False,(220,205,195))
    canvas.blit(t_surf,(W//2-t_surf.get_width()//2,6))
    label="FINISHED! GREAT JOB" if done else task[:20].upper()
    l_surf=small.render(label,False,(140,125,130))
    canvas.blit(l_surf,(W//2-l_surf.get_width()//2,21))
def main():
    task=input("What are you working on?")
    mins=float(input("How many minutes will you focus on this task?"))
    total_sec=max(1,mins*60)
    start_time=time.time()
    warmth=0.09
    done=False
    saved=False
    particles=[]
    smoke=[]
    running=True
    while running:
        dt=clock.tick(30)/1000
        for e in pygame.event.get():
            if e.type==pygame.QUIT:
                running=False    
        elapsed=time.time()-start_time
        remaining=total_sec-elapsed
        if remaining>0:
            target_warmth=0.1+0.9*(elapsed/total_sec)
        else:
            done=True
            target_warmth=0
            if not saved:
                save_session(task,mins)
                play_chime()
                saved=True
        speed=0.45 if done else 1.5
        warmth+=(target_warmth-warmth)*min(1,dt*speed)
        if warmth >0.03 and random.random()<warmth *1.5:
            for _ in range(int(warmth*6)+1):
                particles.append([
                    80+random.uniform(-13,13)*max(0.3,warmth),
                    90+random.uniform(-2,2),
                    random.uniform(-0.15,0.15),
                    random.uniform(-0.4,0.85)*(0.4+warmth*0.7),
                    1
                ])
        if done and warmth >0.01 and random.random()<0.35:
            smoke.append([80+random.uniform(-10,10),86,random.uniform(-0.25,-0.45),1])
        for s in smoke:
            s[0]+=math.sin(s[1]*0.15)*0.15
            s[1]+=s[2]
            s[3]-=0.015
            if s[3] <=0:
                smoke.remove(s)
        draw_scene(warmth,particles,smoke,remaining,task,done)
        screen.blit(pygame.transform.scale(canvas,(W*Scale,H*Scale)),(0,0))
        pygame.display.flip()
    pygame.quit()
if __name__=="__main__":
    main()




    