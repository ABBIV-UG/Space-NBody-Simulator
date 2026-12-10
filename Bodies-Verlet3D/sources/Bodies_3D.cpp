#include <cmath>
#include <iostream>
#include <fstream>
#include <iomanip>
// #include "C:\Users\mrroy\Desktop\Abraham\Universidad\Semestre III\Metodos Numericos\Programas-Metodos-Numericos\Problema_3_cuerpos\include\RK4.hpp"
#include "C:\Users\mrroy\Desktop\Abraham\Universidad\Semestre III\Metodos Numericos\Programas-Metodos-Numericos\Problema_3_cuerpos\Bodies-Verlet3D\include\Bodies_3D.hpp"

Bodies::Bodies(double Mass, double X_0, double Y_0, double Z_0, double V_X_0, double V_Y_0, double V_Z_0, double h):
    mass(Mass),
    Position_X(X_0),
    Position_Y(Y_0),
    Position_Z(Z_0),
    Velocity_X(V_X_0),
    Velocity_Y(V_Y_0),
    Velocity_Z(V_Z_0),
    step(h)
    {
     Acceletarion_x = 0.0;
     Acceletarion_y = 0.0;
     Acceletarion_z = 0.0;
     Past_Acceletarion_x = 0.0;
     Past_Acceletarion_y = 0.0;
     Past_Acceletarion_z = 0.0;
    }
    void Bodies::Show_state(){
        std::cout << "La posicion del planeta es de: " << Position_X << ',' << Position_Y << std::endl;
        std::cout << "La velocidad del planeta es de: " << Velocity_X << ',' << Velocity_Y << std::endl;
        std::cout << "La masa del planeta es de: " << mass << std::endl;
    }
    double Bodies::Distance(Bodies other){
        return std::hypot(Distance_x(other), Distance_y(other), Distance_z(other)); // requiere C++17
    }
    double Bodies::Distance_x(Bodies other){
        return other.getPosition_X() - getPosition_X();
    }
    double Bodies::Distance_y(Bodies other){
        return other.getPosition_Y() - getPosition_Y();
    }
    double Bodies::Distance_z(Bodies other){
        return other.getPosition_Z() - getPosition_Z();
    }
    double Bodies::Acceleration_to_one_x(Bodies other){
        return 1 * other.getMass() * Distance_x(other) / (Distance(other) * Distance(other) * Distance(other));
    }
    double Bodies::Acceleration_to_one_y(Bodies other){
        return 1 * other.getMass() * Distance_y(other) / (Distance(other) * Distance(other) * Distance(other));
    }
    double Bodies::Acceleration_to_one_z(Bodies other){
        return 1 * other.getMass() * Distance_z(other) / (Distance(other) * Distance(other) * Distance(other));
    }
    void Bodies::Switch_Acceleration_x(){
        Past_Acceletarion_x = Acceletarion_x;
    }
    void Bodies::Switch_Acceleration_y(){
        Past_Acceletarion_y = Acceletarion_y;
    }
    void Bodies::Switch_Acceleration_z(){
        Past_Acceletarion_z = Acceletarion_z;
    }
    double Bodies::Acceleration_total_x(std::vector<Bodies>& Body_counter){
        double Acceleration = 0.0;
        for (const auto& other : Body_counter) {
            if (&other == this) {
                continue; 
            }
            else{
                Acceleration += Acceleration_to_one_x(other);
            }
        } Acceletarion_x = Acceleration;
        return Acceleration;
    }
    double Bodies::Acceleration_total_y(std::vector<Bodies>& Body_counter){
        double Acceleration = 0.0;
        for (const auto& other : Body_counter) {
            if (&other == this) {
                continue; 
            }
            else{
                Acceleration += Acceleration_to_one_y(other);
            }
        }
        Acceletarion_y = Acceleration;
        return Acceleration;
    }
    double Bodies::Acceleration_total_z(std::vector<Bodies>& Body_counter){
        double Acceleration = 0.0;
        for (const auto& other : Body_counter) {
            if (&other == this) {
                continue; 
            }
            else{
                Acceleration += Acceleration_to_one_z(other);
            }
        }
        Acceletarion_z = Acceleration;
        return Acceleration;
    }
    void Bodies::Inicializate_Acceleration(std::vector<Bodies>& Body_counter){
        Acceletarion_x = Acceleration_total_x(Body_counter);
        Acceletarion_y = Acceleration_total_y(Body_counter);
        Acceletarion_z = Acceleration_total_z(Body_counter);
    }
    void Bodies::add_Body(std::vector<Bodies>& Body_counter){
        Body_counter.push_back(*this);
    }
    double Bodies::Update_Velocity_X(){
        Velocity_X = Velocity_X + 0.5 * step * ( Past_Acceletarion_x + Acceletarion_x);
        return Velocity_X;
    }
    double Bodies::Update_Velocity_Y(){
        Velocity_Y = Velocity_Y + 0.5 * step * ( Past_Acceletarion_y + Acceletarion_y );
        return Velocity_Y;
    }
    double Bodies::Update_Velocity_Z(){
        Velocity_Z = Velocity_Z + 0.5 * step * ( Past_Acceletarion_z + Acceletarion_z );
        return Velocity_Z;
    }
    double Bodies::Update_Position_X(){
        this->Position_X = this->Position_X + this->step * this->Velocity_X + 0.5 * (this->Acceletarion_x * this->step * this->step);
        return Position_X;
    }
    double Bodies::Update_Position_Y(){
        this->Position_Y = this->Position_Y + this->step * this->Velocity_Y + 0.5 * (this->Acceletarion_y * this->step * this->step);
        return Position_Y;
    }
    double Bodies::Update_Position_Z(){
        this->Position_Z = this->Position_Z + this->step * this->Velocity_Z + 0.5 * (this->Acceletarion_z * this->step * this->step);
        return Position_Z;
    }
    double Bodies::getMass(){
        return mass;
    }
    double Bodies::getPosition_X(){
        return Position_X;
    }
    double Bodies::getPosition_Y(){
        return Position_Y;
    }
    double Bodies::getPosition_Z(){
        return Position_Z;
    }
    double Bodies::getVelocity_X(){
        return Velocity_X;
    }
    double Bodies::getVelocity_Y(){
        return Velocity_Y;
    }
    double Bodies::getVelocity_Z(){
        return Velocity_Z;
    }
    double Bodies::getStep(){
        return step;
    }
    double Bodies::Potential_to_one(Bodies other){
        return -(this->getMass() * other.getMass()) / Distance(other);
    }
    double Bodies::Potential_energy(std::vector<Bodies>& Body_counter){
        double Potential = 0.0;
        for (const auto& other : Body_counter) {
            if (&other == this) {
                continue; 
            }
            else{
                Potential += Potential_to_one(other);
            }
        }
        return Potential;
    }
    double Bodies::Kinetic_energy_of_one(){
        return 0.5 * mass * (Velocity_X*Velocity_X + Velocity_Y*Velocity_Y + Velocity_Z*Velocity_Z);
    }
    // double Bodies::Kinetic_energy(std::vector<Bodies>& Body_counter){
    //     double Kinetic = 0.0;
    //     for (const auto& other : Body_counter){
    //             Kinetic += other.Kinetic_energy_of_one();
            
    //     }
    //     return Kinetic;
    // }


void Time_step(std::vector<Bodies>& Body_counter){
    size_t n = Body_counter.size();
    // Este ciclo actualiza las posiciones de los cuerpos
    for (int i  = 0; i < n ; i++){
        Body_counter[i].Update_Position_X();
        Body_counter[i].Update_Position_Y();
        Body_counter[i].Update_Position_Z();
    } // Este ciclo actualiza la aceleracion de los cuerpos
    for (int i = 0; i < n ; i++){
        Body_counter[i].Switch_Acceleration_x();
        Body_counter[i].Switch_Acceleration_y();
        Body_counter[i].Switch_Acceleration_z();
        Body_counter[i].Acceleration_total_x(Body_counter);
        Body_counter[i].Acceleration_total_y(Body_counter);
        Body_counter[i].Acceleration_total_z(Body_counter);
    } // Este ciclo actualiza la velocidad de los ciclos
    for (int i = 0; i < n ; i++){
        Body_counter[i].Update_Velocity_X();
        Body_counter[i].Update_Velocity_Y();
        Body_counter[i].Update_Velocity_Z();
    }

}
void Output_positions(std::vector<Bodies>& Body_counter, int Simulation_time, std::string Output_name, int Presition){
    int n = Body_counter.size();
    std::string File_name = Output_name + std::string(".csv");
    std::ofstream archivo(File_name);
    archivo << std::fixed << std::setprecision(Presition);

    if (!archivo.is_open()) {
        std::cout << "No se pudo crear el archivo\n";}

    for( int i = 0; i < Simulation_time ; i++){

        archivo << i * Body_counter[0].getStep();
        
        for (int j = 0; j < n ; j++){

            archivo << ',' << Body_counter[j].getPosition_X() << ',' << Body_counter[j].getPosition_Y()<< ',' << Body_counter[j].getPosition_Z() ;
        }
        archivo << '\n';
        Time_step(Body_counter);
    }}