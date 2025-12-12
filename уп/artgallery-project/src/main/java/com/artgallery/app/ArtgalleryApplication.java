package com.artgallery.app;

import com.artgallery.app.model.*;
import com.artgallery.app.repository.*;
import org.springframework.boot.*;
import org.springframework.boot.autoconfigure.*;
import org.springframework.context.annotation.Bean;

@SpringBootApplication
public class ArtgalleryApplication {
    public static void main(String[] args) {
        SpringApplication.run(ArtgalleryApplication.class, args);
    }

    @Bean
    CommandLineRunner initData(ArtistRepository artistRepo,
                               PaintingRepository paintingRepo,
                               ExhibitionRepository exhibitionRepo,
                               SaleRepository saleRepo,
                               UserRepository userRepo) {
        return args -> {
            if (userRepo.count() == 0) {
                userRepo.save(new User(null, "admin", "admin123", "ADMIN", "Administrator"));
                userRepo.save(new User(null, "seller", "sell123", "OPERATOR", "Gallery Seller"));
            }
            if (artistRepo.count() == 0) {
                var a1 = artistRepo.save(new Artist(null, "Ivan Aivazovsky", "Russian Romantic painter"));
                var a2 = artistRepo.save(new Artist(null, "Claude Monet", "French Impressionist"));
                var p1 = paintingRepo.save(new Painting(null, "Seascape", 1873, 12000.0, a1, null, "AVAILABLE"));
                var p2 = paintingRepo.save(new Painting(null, "Water Lilies", 1906, 25000.0, a2, null, "AVAILABLE"));
                var ex = exhibitionRepo.save(new Exhibition(null, "Impressionists", "2025-06-01", "2025-09-01", "Main Hall"));
                p2.setExhibition(ex); paintingRepo.save(p2);
                saleRepo.save(new Sale(null, p1, "Museum X", "2025-05-10", 12000.0, userRepo.findByUsername("seller").get()));
            }
        };
    }
}
