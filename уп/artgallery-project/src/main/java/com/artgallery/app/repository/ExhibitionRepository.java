package com.artgallery.app.repository;
import com.artgallery.app.model.Exhibition;
import org.springframework.data.jpa.repository.JpaRepository;
public interface ExhibitionRepository extends JpaRepository<Exhibition, Long> {}
