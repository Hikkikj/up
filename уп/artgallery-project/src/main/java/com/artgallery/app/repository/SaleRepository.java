package com.artgallery.app.repository;
import com.artgallery.app.model.Sale;
import org.springframework.data.jpa.repository.JpaRepository;
public interface SaleRepository extends JpaRepository<Sale, Long> {}
