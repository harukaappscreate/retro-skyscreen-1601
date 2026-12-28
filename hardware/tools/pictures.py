# images/skin_board.jpg, lamp_board.jpg, stand_board.jpg: pictures of the finished boards.   python3 pictures.py   (runs look.py)
import subprocess,cv2,numpy as np
BG=(48,41,35); O='../../images/'
for k,z,w in(('skin',10,2000),('lamp',24,2000),('stand',14,1800)):
    subprocess.run(['python3','look.py',k,str(z)],check=True,capture_output=True); a=cv2.imread(f'/tmp/sky_{k}_front.png'); a[np.load(f'/tmp/sky_{k}_front_k.npy')==0]=BG; a=cv2.resize(a,(w,round(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA); m=30; c=np.zeros((a.shape[0]+2*m,w+2*m,3),np.uint8); c[:]=BG; c[m:-m,m:-m]=a; cv2.imwrite(O+k+'_board.jpg',c,[cv2.IMWRITE_JPEG_QUALITY,88]); print(k,c.shape)
