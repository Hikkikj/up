package com.artgallery.app.repository;
import com.artgallery.app.model.Artist;
import org.springframework.data.jpa.repository.JpaRepository;
public interface ArtistRepository extends JpaRepository<Artist, Long> {}
