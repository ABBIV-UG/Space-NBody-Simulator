#include "Proyecto_3D.hpp"
#include <fstream>
#include <iomanip>

int main(){
    double def_step = 0.00001;
    std::vector<Bodies> All_Bodies;
    Bodies cuerpo1(1.0, -1.0,  0.0,  0.0,  0.306893,  0.108694,  0.062755, def_step);

    // Cuerpo 2
    Bodies cuerpo2(1.0,  1.0,  0.0,  0.0,  0.306893,  0.108694,  0.062755, def_step);

    // Cuerpo 3 (en el centro, compensando el momento lineal total)
    Bodies cuerpo3(1.0,  0.0,  0.0,  0.0, -0.613786, -0.217388, -0.125510, def_step);
    
    cuerpo1.add_Body(All_Bodies);
    cuerpo2.add_Body(All_Bodies);
    cuerpo3.add_Body(All_Bodies);
    for (Bodies& other : All_Bodies){
        other.Initialize_Acceleration(All_Bodies);
    }

    std::cout << All_Bodies.size() << std::endl;
    
    Output_positions(All_Bodies,1500000,"Cuerpos_3D");

    All_Bodies[0].Show_state();
    All_Bodies[1].Show_state();
    All_Bodies[2].Show_state();
    // All_Bodies[3].Show_state();
    // All_Bodies[4].Show_state();
    std::cout << "Ha compilado" << std::endl;
}