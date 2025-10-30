## make a vector class
## has self.x, self.y, self.y
## make a sphere class
## has self.x,y,z,r
## make a point class
## has self.x,y,z



import numpy as np
import matplotlib.pyplot as plt


 
class Screen:
    def __init__(self, dimZ, dimY, res, dist):
        #self.screen[3, 5] is z = 3, y = 5 ie 3 across, 5 down
        self.screenVectors  = []
        self.screen = []
        self.screenVectorsPrint = []
        self.res = res
        
        self.x = dist
        self.y = dimY
        self.z = dimZ

        self.zPx = 1 + self.z//self.res
        self.yPx = 1 + self.y//self.res
        
        for i in np.arange(0, self.y, self.res):
            screenColVecs = []
            screenCol = []
            screenColVecsPrint = []
            for j in np.arange(0, self.z, self.res):
                screenColVecs.append(Vector(self.x, i-self.y/2, j-self.z/2))
                screenCol.append(0)
                screenColVecsPrint.append(str(Vector(self.x, i-self.y/2, j-self.z/2)))
            self.screenVectors.append(screenColVecs)
            self.screen.append(screenCol)
            self.screenVectorsPrint.append(screenColVecsPrint)


class VectorRaw:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
    
    def length(self):
        return np.sqrt(self.x**2 + self.y**2 + self.z**2)

    def __add__(self, v2):
        return Vector(self.x + v2.x, self.y + v2.y, self.z + v2.z)

    def __sub__(self, v2):
        return Vector(self.x - v2.x, self.y - v2.y, self.z - v2.z)

    def __mul__(self, scalar):
        return Vector(self.x * scalar, self.y * scalar, self.z * scalar)

    def __truediv__(self, denom):
        return Vector(self.x/denom, self.y/denom, self.z/denom)
     
    def __str__(self):
        return "(" + str(self.x) + ", " + str(self.y) + ", " + str(self.z) + ")"

    

class Vector(VectorRaw):
    def norm(self):
        return Vector(self.x, self.y, self.z)/self.length()

    def minDist(self, p1, origin = VectorRaw(0, 0, 0)):
        kappa = (dot(self, p1) - dot(self, origin))/(self.length()**2)
        return (p1 - (self * kappa + origin)).length()

    def intersection(self, s1, origin = VectorRaw(0, 0, 0)):
        #intesection points between vector self and sphere s1, where vector self origin is origin
        centre = Vector(s1.x, s1.y, s1.z)
        if self.minDist(centre, origin) > s1.r:
            return None
        elif self.minDist(centre, origin) == s1.r:
            kappa = (dot(self, s1) - dot(self, origin))/(self.length()**2)
            return self * kappa + origin
            #return ((self * kappa),)
        else:
            a = self.x**2 + self.y**2 + self.z**2
            b = 2 * ((origin.x - centre.x) * self.x + (origin.y - centre.y) * self.y + (origin.z - centre.z) * self.z)
            c = (origin.x - centre.x)**2 + (origin.y - centre.y)**2 + (origin.z - centre.z)**2 - s1.r**2
            k1 = (-b + np.sqrt(b**2 - 4 * a * c))/(2 * a)
            k2 = (-b - np.sqrt(b**2 - 4 * a * c))/(2 * a)
            #return closest first
            if k1 < 0 and k2 < 0:
                #print(k1)
                #print(k2)
                return None
            else:
                if k1 < 0:
                    k1 = k2
             
                if k1 > 0 and k2 > 0:
                    k1 = min(k1, k2)
            
            return (self * k1) + origin   
            #return (self * k1, self * k2)
    
class Sphere:
    #col = [[ambient], [diffuse], [specular]]
    def __init__(self, x, y, z, r, col = [Vector(.1, 0, 0), Vector(2, 0, 0), Vector(1, 1, 1)]):

        self.x = x
        self.y = y
        self.z = z
        self.r = r
        self.col = col

    def __eq__(self, other): 
        if not isinstance(other, Sphere):
            # don't attempt to compare against unrelated types
            return NotImplemented

        return self.x == other.x and self.y == other.y and self.z == other.z and self.r == other.r and self.col == other.col
        
class Point(Vector):
    pass            

def dot(v1, v2):
    return (v1.x * v2.x) + (v1.y * v2.y) + (v1.z * v2.z)

def mult(v1, v2):
    return Vector(v1.x * v2.x, v1.y * v2.y, v1.z * v2.z)

def traceRay(v1, origin, li, objList, light, shine):
    intList = []
    for sp in objList:
        #list of all intersections with objects
        
        intersection = v1.intersection(sp, origin)
        if intersection is not None:
           
            #print("b")
            intList.append([intersection, (intersection - origin).length(), sp])
        
    if intList == []:
        return None
    else:
        #print(intList)
        #get first  object intersected with as [vector of intersection, distance between origin and intersection, object intersected]
        firstInt = sorted(intList, key=lambda l:l[1], reverse=False)[0]
        sp = firstInt[2]
        normSphere = (firstInt[0] - Vector(sp.x, sp.y, sp.z)).norm()
                   
        origin = firstInt[0] + normSphere*1e-4
        bright = brightness(origin, sp, li, objList,light, shine)
    
        N = normSphere
        V = firstInt[0].norm()
        
        direction = V - N * (2 * dot(V, N))
        #returns [brightness at point hit, reflected rays direction, point hit as vector, object hit as Sphere]
        return [bright, direction, origin, sp]
    
                           
def cross(v1, v2):
    x = abs(v1.y * v2.z - v1.z * v2.y)
    y = abs(v1.x * v2.z - v1.z * v2.x)
    z = abs(v1.x * v2.y - v1.y * v2.x)
    return Vector(x, y, z)

def brightness(v1, obj1, li, objList, light, shine):
    #check if intersection between (li - v1) is null for all objects (i.e. not shadowed)
    #then get blinn phong brightness
    #obj1 is object that v1 has intersected; required for taking a small step normal away from object

    #blinn phong brightness paramters
    

    normSphere = (v1 - Vector(obj1.x, obj1.y, obj1.z)).norm()
    shadowed = False
    if objList != []:
        for sp in objList:
        
            intersect = (li-v1).intersection(sp, li)
            
            if intersect is not None:
                int2LightDist = intersect.minDist(li)
                v12LightDist = v1.minDist(li)
                if int2LightDist < v12LightDist:
                    
                    shadowed = True
            
    if shadowed:
    
        brightVec = Vector(0, 0, 0)
    else:
        brightVec = mult(obj1.col[0],light[0]) + mult(obj1.col[1],light[1]) * dot((li - v1).norm(), normSphere) + mult(obj1.col[2],light[2]) * dot(normSphere, (((li - v1).norm() - v1.norm())/((li - v1).norm() - v1.norm()).length()))**(shine/4)
    return [brightVec.x, brightVec.y, brightVec.z]


def render(sc, objList, li, light, shine):
    #sc = screen, objList = [sphere1, sp2, sp3..]
    
    for zCol in range(int(sc.zPx)):
        for yCol in range(int(sc.yPx)):
                
            #depth of reflections
            maxDepth = 3
            origin = Vector(0, 0, 0)
            v1 = sc.screenVectors[zCol][yCol]
            hitList = []
            reflections = []
            sp = 0
            
            for i in range(0, maxDepth):
                #dont reflect off yourself
               
                hit = traceRay(v1, origin, li, objList, light, shine)
                if hit is None or hit[3] == sp:
                    sp = 0
                    break
                else:
                    
                    #print("a")
                    hitList.append(hit)
                    reflections.append(hit[0])
                    v1 = hit[1]
                    origin = hit[2]
                    sp = hit[3]
                    #print(sp)
            finalColour = [0, 0, 0]
            #if len(reflections) != 0:
                #print(reflections)
            numR = len(reflections)
            for x in range(numR):
                for y in range(3):
                    finalColour[y] += reflections[x][y] * 1.4**-x
                    finalColour = [a / numR**0.2 for a in finalColour]
                
                               
            sc.screen[zCol][yCol] = finalColour
            
       
   
    plt.imshow(sc.screen)
    plt.show()

def main():

    print("Rendering...")

    light = [Vector(.1, .1, .1), Vector(.6, .6, .6), Vector(1, 1, 1)]
    shine = 100

    #x, y, z
    s1 = Sphere(9,0,0,3) #middle red
    #s2 = Sphere(11,1.8,1.8,0.7,col = [Vector(0, .1, 0), Vector(0, 2, 0), Vector(1, 1, 1)]) #back green
    s3 = Sphere(5,-1,-2,1,col = [Vector(0, .1, 0), Vector(0, 2, 0), Vector(1, 1, 1)]) #front green
    s4 = Sphere(4,0,1,0.5,col = [Vector(0, 0, .1), Vector(0, 0, 2), Vector(1, 1, 1)]) #front blue
    #ground = s4 = Sphere(0,10000,0,9980,col = [Vector(.1, .1, .1), Vector(2, 2, 2), Vector(1, 1, 1)])
    #s5 = Sphere(5,25,0,20,col = [Vector(.1, 0, .1), Vector(2, 0, 2), Vector(1, 1, 1)]) #front blue
    #z, y, res, x
    sc = Screen(5, 5, 0.01, 2.5)
    
    #light is origin (4, 2, 0)
    li = Vector(0, 5, 3)
    render(sc, [s1, s3, s4], li, light, shine)
    v1 = Vector(1,1,1)
    
if __name__ == "__main__":
    main()
