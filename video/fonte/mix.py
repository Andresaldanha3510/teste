import subprocess
# (voice_start, voice_end, video_place, tempo)
segs=[
 (0.00,1.20, 0.00,1.10),  # Agenda no papel?
 (1.48,2.72, 1.08,1.10),  # Paciente que falta?
 (2.95,4.20, 2.15,1.10),  # Dinheiro escapando?
 (4.63,5.30, 3.25,1.00),  # Chega.
 (5.53,7.18, 3.90,1.00),  # Conheça o ClinicaSys Pro.
 (7.28,10.09,5.50,1.10),  # O sistema completo...
 (10.18,12.76,8.00,1.00), # Sua clínica inteira...
 (12.91,16.65,10.55,1.00),# Agenda por dentista...
 (16.76,18.83,14.30,1.00),# A semana toda sob controle
 (18.94,22.44,17.10,1.00),# Confirmações... Menos faltas
 (22.50,25.62,20.85,1.00),# Prontuário...
 (25.69,27.67,24.60,1.00),# Orçamentos...
 (27.76,29.62,27.35,1.00),# Caixa do dia
 (29.70,33.61,30.05,1.00),# Radar...
 (33.73,35.21,34.55,1.00),# Tudo em um só lugar
 (35.32,35.96,36.38,1.00),# E o melhor:
 (36.05,40.14,37.02,1.00),# licença vitalícia...
 (40.28,46.76,41.70,1.045),# Veja funcionando agora...
]
inputs=['-i','../music2.wav','-i','voz.mp3']
fl=[]; labels=[]
fl.append('[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=7,asplit=%d%s'%(len(segs),''.join('[v%d]'%i for i in range(len(segs)))))
for i,(a,b,p,tp) in enumerate(segs):
    f='[v%d]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS'%(i,a,b)
    if tp!=1.0: f+=',atempo=%.3f'%tp
    f+=',afade=t=in:d=0.03,afade=t=out:st=%.3f:d=0.06'%(max(0,(b-a)/tp-0.06))
    f+=',adelay=%d|%d[s%d]'%(p*1000,p*1000,i); fl.append(f); labels.append('[s%d]'%i)
fl.append(''.join(labels)+'amix=inputs=%d:normalize=0:dropout_transition=0,apad=whole_dur=48,atrim=0:48[voice]'%len(segs))
fl.append('[voice]asplit=2[vo][sc]')
fl.append('[0:a]volume=0.72[mus]')
fl.append('[mus][sc]sidechaincompress=threshold=0.025:ratio=10:attack=15:release=350:makeup=1[duck]')
fl.append('[duck][vo]amix=inputs=2:normalize=0,alimiter=limit=0.89,atrim=0:48[out]')
cmd=['ffmpeg','-y','-loglevel','error',*inputs,'-filter_complex',';'.join(fl),'-map','[out]','-ar','48000','mix.wav']
subprocess.run(cmd,check=True)
print('ok')
