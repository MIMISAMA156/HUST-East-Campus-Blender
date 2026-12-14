from atelier import *
import life
def build():
    mesh={}
    specs=[(1555,1.67),(1562,1.49),(1568,1.55),(1592,1.48),(1746,1.78),(2017,1.5),(2103,1.46),(2105,1.68)]
    rng=random.Random(9072)
    def car(idx,x,y,z,a):
        if idx not in mesh:
            life.PEOPLE.append(specs[idx])
            mesh[idx]=life.pedestrian(len(life.PEOPLE)-1)
            life.PEOPLE.pop()
        obj=link(db.objects.new('行车  |  '+str(idx),mesh[idx]),7)
        obj.location=(x,y,z);obj.rotation_euler.z=a
        return obj
    for i in range(8):
        direction=1 if i%2==0 else -1
        x0=(-372+118*(i//2)+rng.uniform(-24,24))*direction
        def at(x):return (x,-90.803-.07037*x-direction*2.744,.006)
        ob=car([6,1,3,0,5,4,2,7][i],*at(x0),-.0702+(pi if direction==-1 else 0))
        life._motion(ob,at(x0),at(x0+354*direction),1,1440)
    for j,(x,y,a,n) in enumerate([(-83.5,97.25,-.043,6),(16,109.4,.04,7),(-171,15.82,0.,6),(-225,-207,.0,6),(17,-223,-.057,11)]):
        B=Batch(7,'停车位  |  校内')
        B.box(rd,x,y,-.033,n*2.87,5.76,.059,a)
        for i in range(n):
            k=(i-(n-1)/2)*2.86
            X=x+cos(a)*k;Y=y+sin(a)*k
            if rng.random()>.19:
                car(rng.randrange(8),X,Y,0,a+pi*.5+rng.choice([0,pi])+rng.uniform(-.035,.035))
            B.box(white,X-1.42,Y,.001,.056,5.34,.009,a)
        B.finish()
