#include "Proyecto_3D.hpp"


int main(){
    const double M_central   = 1000.0;
    const double m_particula = 1e-6;    // casi sin masa (G = 1)
    const double h           = 0.01;    // paso de tiempo
    const int    pasos       = 5000;  // tiempo total = pasos * h
    const int    anillos     = 6;
    const int    por_anillo  = 40;      // particulas por anillo (total = 200)
    const double R_min       = 10.0;    // radio del anillo 1
    const double R_max       = 45.0;    // radio del anillo 6
    const double Z_max       = 1.5;     // las alturas quedan en [-Z_max, Z_max]

    const double PI = std::acos(-1.0);

    std::vector<Bodies> All_Bodies;
    All_Bodies.emplace_back(M_central, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, h);

    const int N = anillos * por_anillo;
    for (int i = 0; i < N; i++){
        int anillo = i % anillos;          // 0,1,...,7,0,1,... -> orden de los anillos
        int k      = i / anillos;          // posicion dentro de su anillo

        double R   = R_min + (R_max - R_min) * anillo / (anillos - 1);
        // angulo uniforme dentro del anillo, con un desfase distinto por anillo
        double phi = 2.0 * PI * (k + 0.5 * anillo / anillos) / por_anillo;
        // altura en [-Z_max, Z_max], repartida sin patron aparente
        double z   = Z_max * (2.0 * std::fmod(i * 0.6180339887498949, 1.0) - 1.0);

        // velocidad tangencial horizontal que equilibra la componente horizontal de la gravedad
        double r3  = std::sqrt(R * R + z * z);
        double v   = std::sqrt(M_central * R * R / (r3 * r3 * r3));

        All_Bodies.emplace_back(m_particula,
            R * std::cos(phi), R * std::sin(phi), z,
            -v * std::sin(phi), v * std::cos(phi), 0.0,
            h);
    }

    for (Bodies& body : All_Bodies){
        body.Initialize_Acceleration(All_Bodies);
    }

    std::cout << All_Bodies.size() << " cuerpos" << std::endl;

    // Cambia el nombre segun el metodo con el que compiles
    Output_positions(All_Bodies, pasos, "Cuerpos_3D",6);
    std::cout << "Ha compilado" << std::endl;
}