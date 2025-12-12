package com.artgallery.app.repository;
import com.artgallery.app.model.Painting;
import org.springframework.data.jpa.repository.JpaRepository;
public interface PaintingRepository extends JpaRepository<Painting, Long> {}
