#include <cmath>
#include <iostream>
#include <fstream>
#include <iomanip>
#include "C:\Users\mrroy\Desktop\Abraham\Universidad\Semestre III\Metodos Numericos\Programas-Metodos-Numericos\Problema_3_cuerpos\Bodies-RK4\include\Bodies.hpp"

Bodies::Bodies(double Mass, double X_0, double Y_0, double V_X_0, double V_Y_0, double h):
    mass(Mass),
    Position_X(X_0),
    Position_Y(Y_0),
    Velocity_X(V_X_0),
    Velocity_Y(V_Y_0),
    step(h)
    {
     Acceletarion_y = 0.0;
     Acceletarion_x = 0.0;
     Past_Acceletarion_x = 0.0;
     Past_Acceletarion_y = 0.0;
    }
    void Bodies::Show_state(){
        std::cout << "La posicion del planeta es de: " << Position_X << ',' << Position_Y << std::endl;
        std::cout << "La velocidad del planeta es de: " << Velocity_X << ',' << Velocity_Y << std::endl;
        std::cout << "La masa del planeta es de: " << mass << std::endl;
    }
    double Bodies::Distance(Bodies other){
        return hypot( other.getPosition_X() - getPosition_X(),other.getPosition_Y() - getPosition_Y() );
    }
    double Bodies::Distance_x(Bodies other){
        return other.getPosition_X() - getPosition_X();
    }
    double Bodies::Distance_y(Bodies other){
        return other.getPosition_Y() - getPosition_Y();
    }
    double Bodies::Acceleration_to_one_x(Bodies other){
        return 1 * other.getMass() * Distance_x(other) / (Distance(other) * Distance(other) * Distance(other));
    }
    double Bodies::Acceleration_to_one_y(Bodies other){
        return 1 * other.getMass() * Distance_y(other) / (Distance(other) * Distance(other) * Distance(other));
    }
    void Bodies::Switch_Acceleration_x(){
        Past_Acceletarion_x = Acceletarion_x;
    }
    void Bodies::Switch_Acceleration_y(){
        Past_Acceletarion_y = Acceletarion_y;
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
    void Bodies::Inicializate_Acceleration(std::vector<Bodies>& Body_counter){
        Acceletarion_x = Acceleration_total_x(Body_counter);
        Acceletarion_y = Acceleration_total_y(Body_counter);
    }
    double Bodies::Angle(Bodies other){
        return std::atan((getPosition_Y() - other.getPosition_Y()) / (getPosition_X() - other.getPosition_X()));
    }
    void Bodies::add_Body(std::vector<Bodies>& Body_counter){
        Body_counter.push_back(*this);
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
    double Bodies::getVelocity_X(){
        return Velocity_X;
    }
    double Bodies::getVelocity_Y(){
        return Velocity_Y;
    }
    double Bodies::getStep(){
        return step;
    }
    double Bodies::Potential_to_one(Bodies other){
        return -(this->getMass() * other.getMass()) / Distance(other);
    }
struct Derivative{
    double dx, dy, dvx, dvy;
};

// Evalua las derivadas de TODOS los cuerpos en un mismo estado
static std::vector<Derivative> Evaluate(std::vector<Bodies>& State){
    std::vector<Derivative> k;
    k.reserve(State.size());
    for (auto& body : State){
        double ax = body.Acceleration_total_x(State);
        double ay = body.Acceleration_total_y(State);
        k.push_back({body.Velocity_X, body.Velocity_Y, ax, ay});
    }
    return k;
}

// Estado intermedio: y(n) + h * k
static std::vector<Bodies> Advance(const std::vector<Bodies>& Base, const std::vector<Derivative>& k, double factor){
    std::vector<Bodies> State = Base;
    for (size_t i = 0; i < State.size(); i++){
        double h = factor * State[i].step;
        State[i].Position_X += h * k[i].dx;
        State[i].Position_Y += h * k[i].dy;
        State[i].Velocity_X += h * k[i].dvx;
        State[i].Velocity_Y += h * k[i].dvy;
    }
    return State;
}

double Potential_energy(std::vector<Bodies>& Body_counter){
        double Potential = 0.0;
        for (auto& other : Body_counter) {
            Potential += other.Potential_energy_of_one(Body_counter);
        }
        return Potential * 0.5;
    }

double Kinetic_energy_one(Bodies other){
    return 0.5 * other.getMass() * pow(hypot(other.getVelocity_X(),other.getVelocity_Y()),2);
}
double Kinetic_energy(std::vector<Bodies>& Body_counter){
    double Kinetic = 0.0;
    for (const auto& other : Body_counter) {
            Kinetic += Kinetic_energy_one(other);
    }
    return Kinetic;
}
double Bodies::Potential_energy_of_one(std::vector<Bodies>& Body_counter){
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

// Runge-Kutta de cuarto orden aplicado al sistema completo
void Time_step(std::vector<Bodies>& Body_counter){
    std::vector<Derivative> k1 = Evaluate(Body_counter);
    std::vector<Bodies> State_2 = Advance(Body_counter, k1, 0.5);
    std::vector<Derivative> k2 = Evaluate(State_2);
    std::vector<Bodies> State_3 = Advance(Body_counter, k2, 0.5);
    std::vector<Derivative> k3 = Evaluate(State_3);
    std::vector<Bodies> State_4 = Advance(Body_counter, k3, 1.0);
    std::vector<Derivative> k4 = Evaluate(State_4);

    for (size_t i = 0; i < Body_counter.size(); i++){
        Bodies& body = Body_counter[i];
        double h = body.step / 6.0;
        body.Position_X += h * (k1[i].dx  + 2.0 * k2[i].dx  + 2.0 * k3[i].dx  + k4[i].dx);
        body.Position_Y += h * (k1[i].dy  + 2.0 * k2[i].dy  + 2.0 * k3[i].dy  + k4[i].dy);
        body.Velocity_X += h * (k1[i].dvx + 2.0 * k2[i].dvx + 2.0 * k3[i].dvx + k4[i].dvx);
        body.Velocity_Y += h * (k1[i].dvy + 2.0 * k2[i].dvy + 2.0 * k3[i].dvy + k4[i].dvy);
    }
}

void Output_positions(std::vector<Bodies>& Body_counter, int Simulation_time, std::string Output_name, int Presition, bool Output_energy){
    int n = Body_counter.size();
    std::string File_name = Output_name + std::string(".csv");
    std::ofstream archivo(File_name);
    archivo << std::fixed << std::setprecision(Presition);
    if (Output_energy){
    std::ofstream archivo_energy("Energy.csv");
    archivo_energy << std::fixed << std::setprecision(Presition);

    if (!archivo.is_open()) {
        std::cout << "No se pudo crear el archivo\n";}

    for( int i = 0; i < Simulation_time ; i++){

        archivo << i * Body_counter[0].getStep();
        archivo_energy << i * Body_counter[0].getStep() << ',' << Kinetic_energy(Body_counter) << ',' << Potential_energy(Body_counter) << ',' << Kinetic_energy(Body_counter) + Potential_energy(Body_counter) << std::endl;
        
        for (int j = 0; j < n ; j++){

            archivo << ',' << Body_counter[j].getPosition_X() << ',' << Body_counter[j].getPosition_Y() ;
        }
        archivo << '\n';
        Time_step(Body_counter);
    }}
    else{
    if (!archivo.is_open()) {
        std::cout << "No se pudo crear el archivo\n";}

    for( int i = 0; i < Simulation_time ; i++){

        archivo << i * Body_counter[0].getStep();
        
        for (int j = 0; j < n ; j++){

            archivo << ',' << Body_counter[j].getPosition_X() << ',' << Body_counter[j].getPosition_Y() ;
        }
        archivo << '\n';
        Time_step(Body_counter);
    }}}