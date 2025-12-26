import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

// Shared resource class
class Train {
    private int availableSeats = 5;

    // synchronized method prevents race condition
    public synchronized void bookSeat(String passenger, int seatsRequested) {
        System.out.println(passenger + " trying to book " + seatsRequested + " seat(s)");

        if (seatsRequested <= availableSeats) {
            System.out.println("Seats available. Booking for " + passenger);
            try {
                Thread.sleep(1000); // simulate processing delay
            } catch (InterruptedException e) {
                System.out.println("Booking interrupted");
            }
            availableSeats -= seatsRequested;
            System.out.println("Booking successful for " + passenger);
            System.out.println("Seats left: " + availableSeats);
        } else {
            System.out.println("Booking failed for " + passenger +
                    " (Not enough seats)");
        }
        System.out.println("----------------------------------");
    }
}

// Task class implementing Runnable
class Passenger implements Runnable {
    private Train train;
    private String name;
    private int seats;

    public Passenger(Train train, String name, int seats) {
        this.train = train;
        this.name = name;
        this.seats = seats;
    }

    @Override
    public void run() {
        train.bookSeat(name, seats);
    }
}

public class RailwayReservationSystem {
    public static void main(String[] args) {

        Train train = new Train();

        // Creating a thread pool
        ExecutorService service = Executors.newFixedThreadPool(3);

        // Multiple users booking simultaneously
        Passenger p1 = new Passenger(train, "Harish", 2);
        Passenger p2 = new Passenger(train, "Ananya", 2);
        Passenger p3 = new Passenger(train, "Rahul", 2);
        Passenger p4 = new Passenger(train, "Sneha", 1);

        service.execute(p1);
        service.execute(p2);
        service.execute(p3);
        service.execute(p4);
        service.shutdown(); // stop accepting new tasks
    }
}
