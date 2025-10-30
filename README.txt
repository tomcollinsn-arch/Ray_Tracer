Tom Collinson

**
This program renders spheres using ray tracing. Blinn-Phong reflections are used, the user may
specify the location, colour , size of spheres and the light source location. Uses custom linear-algebra
classes for vectors. Rays will reflect indefinitely.

To specify location of spheres/light, and colour/Blinn-Phone parameters, user may adjust these
parameters in the main() loop:
shere_object = Sphere(5,-1,-2,1,col = [Vector(0, .1, 0), Vector(0, 2, 0), Vector(1, 1, 1)])
<=>
sphere_object = Sphere(x, y, z, radius, col=[[ambient], [diffuse], [specular]])

Upon running it will render a simple scene