#include "C:\Users\mrroy\Desktop\Abraham\Universidad\Semestre III\Metodos Numericos\Programas-Metodos-Numericos\Problema_3_cuerpos\Bodies-Verlet3D\include\Proyecto_3D.hpp"

// "Nube esferica": un cuerpo central y N particulas en orbita circular alrededor de el.
// Cada particula tiene su propio plano orbital, repartidos uniformemente en todas las
// direcciones, asi que el conjunto forma una esfera (hueca entre R_min y R_max, con grosor).
// Todo es determinista (sin numeros aleatorios): mismos resultados en cada corrida.
int main(){
    const double M_central   = 1000.0;
    const double m_particula = 1e-6;    // casi sin masa: las orbitas son keplerianas (G = 1)
    const double h           = 0.01;    // paso de tiempo
    const int    pasos       = 10000;  // tiempo total = pasos * h
    const int    N           = 50;     // numero de particulas
    const double R_min       = 10.0;
    const double R_max       = 25.0;

    const double PI     = std::acos(-1.0);
    const double dorado = (1.0 + std::sqrt(5.0)) / 2.0;

    std::vector<Bodies> All_Bodies;
    All_Bodies.emplace_back(M_central, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, h);

    for (int i = 0; i < N; i++){
        // 1) Eje del plano orbital n: puntos uniformes sobre la esfera (espiral de Fibonacci)
        double nz  = 1.0 - 2.0 * (i + 0.5) / N;
        double rho = std::sqrt(1.0 - nz * nz);
        double ang = 2.0 * PI * i / dorado;
        double nx  = rho * std::cos(ang);
        double ny  = rho * std::sin(ang);

        // 2) Base ortonormal (e1, e2) del plano perpendicular a n
        double ax = 1.0, ay = 0.0, az = 0.0;          // vector auxiliar no paralelo a n
        if (std::fabs(nx) > 0.9) { ax = 0.0; ay = 1.0; }
        double e1x = ay * nz - az * ny;               // e1 = a x n
        double e1y = az * nx - ax * nz;
        double e1z = ax * ny - ay * nx;
        double norma = std::sqrt(e1x*e1x + e1y*e1y + e1z*e1z);
        e1x /= norma; e1y /= norma; e1z /= norma;
        double e2x = ny * e1z - nz * e1y;             // e2 = n x e1
        double e2y = nz * e1x - nx * e1z;
        double e2z = nx * e1y - ny * e1x;

        // 3) Radio y fase dentro del plano (se reparten sin correlacionarse con el eje)
        double s   = std::fmod(i * 0.6180339887498949, 1.0);
        double r   = R_min + (R_max - R_min) * s;
        double phi = 2.0 * PI * std::fmod(i * 0.7548776662466927, 1.0);
        double v   = std::sqrt(M_central / r);        // velocidad circular

        double c = std::cos(phi), sn = std::sin(phi);
        All_Bodies.emplace_back(m_particula,
            r * (c * e1x + sn * e2x), r * (c * e1y + sn * e2y), r * (c * e1z + sn * e2z),
            v * (-sn * e1x + c * e2x), v * (-sn * e1y + c * e2y), v * (-sn * e1z + c * e2z),
            h);
    }

    for (Bodies& body : All_Bodies){
        body.Inicializate_Acceleration(All_Bodies);
    }

    std::cout << All_Bodies.size() << " cuerpos" << std::endl;

    // Cambia el nombre segun el metodo con el que compiles
    Output_positions(All_Bodies, pasos, "Cuerpos_3D");
    std::cout << "Ha compilado" << std::endl;
}