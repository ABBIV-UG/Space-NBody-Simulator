#include "C:\Users\mrroy\Desktop\Abraham\Universidad\Semestre III\Metodos Numericos\Programas-Metodos-Numericos\Problema_3_cuerpos\Bodies-Verlet\include\Proyecto.hpp"

// "Galaxia espiral": un cuerpo central y 6 brazos de particulas en orbita circular.
// En la solucion exacta cada particula permanece SIEMPRE a la misma distancia del centro,
// por lo que cualquier cambio de radio o de energia es error del integrador.
int main(){
    const double M_central = 1000.0;
    const double m_planeta = 1e-3;    // pequeña: casi no se perturban entre sí
    const double h         = 0.3;     // unos 21 pasos por órbita del planeta interior
    const int    pasos     = 3334;    // tiempo total ≈ 1000
    const double PI        = std::acos(-1.0);

    const std::vector<double> radios = {10.0, 16.0, 25.0};

    std::vector<Bodies> All_Bodies;
    All_Bodies.emplace_back(M_central, 0.0, 0.0, 0.0, 0.0, h);

    for (std::size_t i = 0; i < radios.size(); i++){
        double r     = radios[i];
        double theta = 2.0 * PI * i / radios.size();
        double v     = std::sqrt(M_central / r);   // velocidad circular (G = 1)

        All_Bodies.emplace_back(m_planeta,
                                r * std::cos(theta),  r * std::sin(theta),
                               -v * std::sin(theta),  v * std::cos(theta),
                                h);
    }

    for (Bodies& body : All_Bodies){
        body.Inicializate_Acceleration(All_Bodies);
    }

    // Cambia el nombre según el método con el que compiles
    Output_positions(All_Bodies, pasos, "Orbitas", 6, true);
    std::cout << "Ha compilado" << std::endl;
}